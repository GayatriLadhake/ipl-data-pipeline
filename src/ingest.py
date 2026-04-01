from sqlalchemy import create_engine
import pandas as pd

DB_URL = "mysql+pymysql://root:root@localhost:3306/ipl_db"
engine = create_engine(DB_URL)

# ── Load CSVs ──────────────────────────────────────────────
matches    = pd.read_csv("data/raw/matches.csv")
deliveries = pd.read_csv("data/raw/deliveries.csv")

print(f"Matches loaded:    {len(matches):,} rows")
print(f"Deliveries loaded: {len(deliveries):,} rows")

# ── Push RAW data to MySQL (always keep raw untouched) ─────
matches.to_sql("matches_raw", engine, if_exists="replace", index=False)
deliveries.to_sql("deliveries_raw", engine, if_exists="replace",
                  index=False, chunksize=5000)

print("\nTables created: matches_raw, deliveries_raw")
print("Next step: run clean.py")
