import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine
import os

DB_URL = "mysql+pymysql://root:root@localhost:3306/ipl_db"
engine = create_engine(DB_URL)

# Create output folder for charts
os.makedirs("charts", exist_ok=True)

plt.rcParams["figure.facecolor"] = "#0d1117"
plt.rcParams["axes.facecolor"]   = "#161b22"
plt.rcParams["axes.edgecolor"]   = "#30363d"
plt.rcParams["text.color"]       = "#e6edf3"
plt.rcParams["axes.labelcolor"]  = "#e6edf3"
plt.rcParams["xtick.color"]      = "#8b949e"
plt.rcParams["ytick.color"]      = "#8b949e"
plt.rcParams["grid.color"]       = "#21262d"
plt.rcParams["font.family"]      = "monospace"

GOLD   = "#f0b429"
TEAL   = "#39d353"
CORAL  = "#f85149"
PURPLE = "#a371f7"
BLUE   = "#58a6ff"

print("Generating charts...")

# ── CHART 1: Team Win Rates ────────────────────────────────
df1 = pd.read_sql("""
    SELECT winner AS team, COUNT(*) AS wins
    FROM matches_clean
    GROUP BY winner ORDER BY wins DESC LIMIT 10
""", engine)

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(df1["team"][::-1], df1["wins"][::-1], color=GOLD, height=0.6)
for bar, val in zip(bars, df1["wins"][::-1]):
    ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
            str(val), va="center", color=GOLD, fontsize=11, fontweight="bold")
ax.set_xlabel("Total Wins", fontsize=12)
ax.set_title("IPL All-Time Team Win Leaderboard", fontsize=15,
             fontweight="bold", color=GOLD, pad=15)
ax.grid(axis="x", alpha=0.3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig("charts/1_team_wins.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 1 saved: charts/1_team_wins.png")

# ── CHART 2: Top Run Scorers ───────────────────────────────
df2 = pd.read_sql("""
    SELECT batsman, SUM(batsman_runs) AS total_runs
    FROM deliveries_clean
    GROUP BY batsman ORDER BY total_runs DESC LIMIT 10
""", engine)

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.bar(df2["batsman"], df2["total_runs"], color=BLUE, width=0.6)
for bar, val in zip(bars, df2["total_runs"]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
            f"{int(val):,}", ha="center", va="bottom",
            color=BLUE, fontsize=9, fontweight="bold")
ax.set_ylabel("Total Runs", fontsize=12)
ax.set_title("Top 10 IPL Run Scorers (All Time)", fontsize=15,
             fontweight="bold", color=BLUE, pad=15)
ax.grid(axis="y", alpha=0.3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.xticks(rotation=30, ha="right", fontsize=10)
plt.tight_layout()
plt.savefig("charts/2_top_run_scorers.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 2 saved: charts/2_top_run_scorers.png")

# ── CHART 3: Toss-to-Win % by Season ──────────────────────
df3 = pd.read_sql("""
    SELECT season,
           ROUND(SUM(is_toss_winner_match_winner)*100.0/COUNT(*),2) AS toss_win_pct
    FROM matches_clean
    GROUP BY season ORDER BY season
""", engine)

fig, ax = plt.subplots(figsize=(14, 5))
ax.plot(df3["season"].astype(str), df3["toss_win_pct"],
        color=TEAL, linewidth=2.5, marker="o", markersize=7, markerfacecolor=GOLD)
ax.axhline(50, color=CORAL, linestyle="--", linewidth=1.5, alpha=0.7, label="50% line")
ax.fill_between(df3["season"].astype(str), df3["toss_win_pct"], 50,
                where=df3["toss_win_pct"] >= 50,
                alpha=0.15, color=TEAL)
ax.fill_between(df3["season"].astype(str), df3["toss_win_pct"], 50,
                where=df3["toss_win_pct"] < 50,
                alpha=0.15, color=CORAL)
ax.set_ylabel("Toss Winner Match Win %", fontsize=12)
ax.set_title("Toss-to-Win Correlation Across IPL Seasons", fontsize=15,
             fontweight="bold", color=TEAL, pad=15)
ax.legend(fontsize=11)
ax.grid(alpha=0.3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.xticks(rotation=45, ha="right", fontsize=9)
plt.tight_layout()
plt.savefig("charts/3_toss_win_correlation.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 3 saved: charts/3_toss_win_correlation.png")

# ── CHART 4: Best Bowler Economy ──────────────────────────
df4 = pd.read_sql("""
    SELECT bowler,
           ROUND(SUM(total_runs)*6.0/COUNT(*), 2) AS economy_rate
    FROM deliveries_clean
    GROUP BY bowler
    HAVING COUNT(*) >= 300
    ORDER BY economy_rate ASC LIMIT 10
""", engine)

fig, ax = plt.subplots(figsize=(12, 6))
colors = [TEAL if e < 7.0 else GOLD for e in df4["economy_rate"]]
bars = ax.barh(df4["bowler"][::-1], df4["economy_rate"][::-1],
               color=colors[::-1], height=0.6)
for bar, val in zip(bars, df4["economy_rate"][::-1]):
    ax.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height()/2,
            str(val), va="center", fontsize=11, fontweight="bold",
            color=TEAL if val < 7.0 else GOLD)
ax.set_xlabel("Economy Rate (runs per over)", fontsize=12)
ax.set_title("Best Bowler Economy Rates in IPL (min 300 balls)",
             fontsize=15, fontweight="bold", color=PURPLE, pad=15)
ax.grid(axis="x", alpha=0.3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig("charts/4_bowler_economy.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 4 saved: charts/4_bowler_economy.png")

print("\nAll 4 charts saved in the 'charts/' folder!")
print("Open the charts folder to view your visualizations.")
