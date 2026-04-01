from sqlalchemy import create_engine, text
import pandas as pd

DB_URL = "mysql+pymysql://root:root@localhost:3306/ipl_db"
engine = create_engine(DB_URL)

def run(title, sql):
    print(f"\n{'='*55}")
    print(f"  {title}")
    print('='*55)
    df = pd.read_sql(sql, engine)
    print(df.to_string(index=False))
    return df

# ── 1. TEAM WIN RATES ──────────────────────────────────────
run("1. TEAM WIN RATES (all seasons)", """
    SELECT
        winner AS team,
        COUNT(*) AS wins
    FROM matches_clean
    GROUP BY winner
    ORDER BY wins DESC
    LIMIT 10
""")

# ── 2. TOP RUN SCORERS ─────────────────────────────────────
run("2. TOP 10 RUN SCORERS (all time)", """
    SELECT
        batsman,
        SUM(batsman_runs)  AS total_runs,
        COUNT(*)           AS balls_faced,
        SUM(is_four)       AS fours,
        SUM(is_six)        AS sixes,
        ROUND(SUM(batsman_runs) * 100.0 / COUNT(*), 2) AS strike_rate
    FROM deliveries_clean
    GROUP BY batsman
    ORDER BY total_runs DESC
    LIMIT 10
""")

# ── 3. BEST BOWLER ECONOMY (min 300 balls) ─────────────────
run("3. BEST BOWLER ECONOMY RATES (min 300 balls)", """
    SELECT
        bowler,
        COUNT(*)  AS balls_bowled,
        SUM(total_runs) AS runs_conceded,
        SUM(is_wicket)  AS wickets,
        ROUND(SUM(total_runs) * 6.0 / COUNT(*), 2) AS economy_rate
    FROM deliveries_clean
    GROUP BY bowler
    HAVING balls_bowled >= 300
    ORDER BY economy_rate ASC
    LIMIT 10
""")

# ── 4. TOSS TO WIN CORRELATION ─────────────────────────────
run("4. TOSS-TO-WIN CORRELATION BY SEASON", """
    SELECT
        season,
        COUNT(*) AS total_matches,
        SUM(is_toss_winner_match_winner) AS toss_winner_won,
        ROUND(
            SUM(is_toss_winner_match_winner) * 100.0 / COUNT(*), 2
        ) AS toss_win_pct
    FROM matches_clean
    GROUP BY season
    ORDER BY season
""")

# ── 5. TOSS DECISION IMPACT (bat vs field) ─────────────────
run("5. TOSS DECISION IMPACT", """
    SELECT
        toss_decision,
        COUNT(*) AS total_matches,
        SUM(is_toss_winner_match_winner) AS toss_winner_won,
        ROUND(
            SUM(is_toss_winner_match_winner) * 100.0 / COUNT(*), 2
        ) AS win_pct
    FROM matches_clean
    GROUP BY toss_decision
""")

# ── 6. WIN MARGIN — auto-detect column names ───────────────
print(f"\n{'='*55}")
print("  6. WIN MARGIN DISTRIBUTION")
print('='*55)

# Check what columns exist in matches_clean
cols_df = pd.read_sql("SHOW COLUMNS FROM matches_clean", engine)
all_cols = cols_df["Field"].tolist()
print(f"  Checking columns... found: {[c for c in all_cols if 'win' in c.lower() or 'margin' in c.lower() or 'result' in c.lower()]}")

# Find the runs margin column
runs_col   = next((c for c in all_cols if c in ["win_by_runs","winner_runs","margin_runs","result_margin"]), None)
wicket_col = next((c for c in all_cols if c in ["win_by_wickets","winner_wickets","margin_wickets"]), None)

if runs_col:
    run(f"6a. WINS BY RUNS MARGIN (col: {runs_col})", f"""
        SELECT
            CASE
                WHEN {runs_col} = 0   THEN 'Won by wickets'
                WHEN {runs_col} <= 10 THEN 'Close (1-10 runs)'
                WHEN {runs_col} <= 40 THEN 'Comfortable (11-40 runs)'
                ELSE 'Dominant (40+ runs)'
            END AS margin_category,
            COUNT(*) AS matches
        FROM matches_clean
        WHERE {runs_col} IS NOT NULL
        GROUP BY margin_category
        ORDER BY matches DESC
    """)
else:
    print("  Could not find runs margin column — printing all column names:")
    print(" ", all_cols)

if wicket_col:
    run(f"6b. WINS BY WICKETS MARGIN (col: {wicket_col})", f"""
        SELECT
            CASE
                WHEN {wicket_col} = 0  THEN 'Won by runs'
                WHEN {wicket_col} <= 2 THEN 'Close (1-2 wickets)'
                WHEN {wicket_col} <= 5 THEN 'Comfortable (3-5 wickets)'
                ELSE 'Dominant (6-10 wickets)'
            END AS margin_category,
            COUNT(*) AS matches
        FROM matches_clean
        WHERE {wicket_col} IS NOT NULL
        GROUP BY margin_category
        ORDER BY matches DESC
    """)

# ── 7. TOP RUN SCORERS PER SEASON (JOIN) ──────────────────
run("7. TOP RUN SCORERS PER SEASON (JOIN)", """
    SELECT
        m.season,
        d.batsman,
        SUM(d.batsman_runs) AS total_runs
    FROM deliveries_clean d
    JOIN matches_clean m ON d.match_id = m.id
    GROUP BY m.season, d.batsman
    ORDER BY m.season ASC, total_runs DESC
    LIMIT 34
""")

# ── 8. PLAYER OF THE MATCH AWARDS ──────────────────────────
run("8. MOST PLAYER OF THE MATCH AWARDS", """
    SELECT
        player_of_match,
        COUNT(*) AS awards
    FROM matches_clean
    WHERE player_of_match != 'Not Awarded'
    GROUP BY player_of_match
    ORDER BY awards DESC
    LIMIT 10
""")

print("\n\nAll analysis complete!")
print("Your pipeline is fully working end to end.")
