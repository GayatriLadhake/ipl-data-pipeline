from sqlalchemy import create_engine
import pandas as pd

DB_URL = "mysql+pymysql://root:root@localhost:3306/ipl_db"
engine = create_engine(DB_URL)

# ══════════════════════════════════════════════
#  PART 1 — CLEAN MATCHES
# ══════════════════════════════════════════════
print("Cleaning matches...")
matches = pd.read_sql("SELECT * FROM matches_raw", engine)
print(f"  Raw rows: {len(matches):,}")

# 1. Drop rows where result or winner is missing
matches = matches[matches["result"].notna()]
matches = matches[matches["winner"].notna()]

# 2. Drop rows missing critical columns
matches.dropna(subset=["season", "team1", "team2", "toss_winner", "toss_decision"], inplace=True)

# 3. Fill optional missing values
matches["city"].fillna("Unknown", inplace=True)
matches["venue"].fillna("Unknown", inplace=True)
matches["player_of_match"].fillna("Not Awarded", inplace=True)

# ── FEATURE ENGINEERING ───────────────────────
# Feature 1: Did toss winner also win the match?
matches["is_toss_winner_match_winner"] = (
    matches["toss_winner"] == matches["winner"]
).astype(int)

# Feature 2: Win margin category using CASE-style logic
def classify_win_margin(row):
    if row["result"] == "runs":
        margin = row.get("win_by_runs", 0)
        if pd.isna(margin) or margin == 0:
            return "unknown"
        if margin <= 10:
            return "close"
        elif margin <= 40:
            return "comfortable"
        else:
            return "dominant"
    elif row["result"] == "wickets":
        margin = row.get("win_by_wickets", 0)
        if pd.isna(margin) or margin == 0:
            return "unknown"
        if margin <= 2:
            return "close"
        elif margin <= 5:
            return "comfortable"
        else:
            return "dominant"
    return "unknown"

matches["win_margin_category"] = matches.apply(classify_win_margin, axis=1)

# Save cleaned matches
matches.to_sql("matches_clean", engine, if_exists="replace", index=False)
print(f"  Clean rows saved: {len(matches):,}")
print("  New features: is_toss_winner_match_winner, win_margin_category")
print("  Table created: matches_clean")


# ══════════════════════════════════════════════
#  PART 2 — CLEAN DELIVERIES
# ══════════════════════════════════════════════
print("\nCleaning deliveries...")
deliveries = pd.read_sql("SELECT * FROM deliveries_raw", engine)
print(f"  Raw rows: {len(deliveries):,}")

# ── Handle different Kaggle dataset versions ──
# Newer datasets use "batter" instead of "batsman"
# and "batting_runs" instead of "batsman_runs"
if "batter" in deliveries.columns:
    deliveries.rename(columns={"batter": "batsman"}, inplace=True)
    print("  Note: renamed 'batter' to 'batsman'")

if "batting_runs" in deliveries.columns:
    deliveries.rename(columns={"batting_runs": "batsman_runs"}, inplace=True)
    print("  Note: renamed 'batting_runs' to 'batsman_runs'")

if "bowler_runs" in deliveries.columns:
    deliveries.rename(columns={"bowler_runs": "total_runs"}, inplace=True)

print(f"  Columns found: {list(deliveries.columns)}")

# 1. Drop rows missing critical fields
critical = ["match_id", "inning", "batting_team", "bowling_team",
            "batsman", "bowler", "total_runs"]
# Only drop columns that actually exist
critical_existing = [c for c in critical if c in deliveries.columns]
deliveries.dropna(subset=critical_existing, inplace=True)

# 2. Fill optional missing fields
for col in ["player_dismissed", "dismissal_kind", "fielder"]:
    if col in deliveries.columns:
        deliveries[col].fillna("none", inplace=True)

# 3. Remove super overs (inning > 2)
deliveries = deliveries[deliveries["inning"] <= 2]

# ── FEATURE ENGINEERING ───────────────────────
# Feature 3: Is it a boundary (4 or 6)?
deliveries["is_boundary"] = deliveries["batsman_runs"].apply(
    lambda x: 1 if x in [4, 6] else 0
)

# Feature 4: Is it a six?
deliveries["is_six"] = deliveries["batsman_runs"].apply(
    lambda x: 1 if x == 6 else 0
)

# Feature 5: Is it a four?
deliveries["is_four"] = deliveries["batsman_runs"].apply(
    lambda x: 1 if x == 4 else 0
)

# Feature 6: Is a wicket taken on this ball?
if "player_dismissed" in deliveries.columns:
    deliveries["is_wicket"] = deliveries["player_dismissed"].apply(
        lambda x: 0 if x == "none" else 1
    )
else:
    deliveries["is_wicket"] = 0

# Save cleaned deliveries
deliveries.to_sql("deliveries_clean", engine, if_exists="replace",
                  index=False, chunksize=5000)
print(f"  Clean rows saved: {len(deliveries):,}")
print("  New features: is_boundary, is_six, is_four, is_wicket")
print("  Table created: deliveries_clean")

print("\nAll cleaning done! Next step: run analyze.py")
