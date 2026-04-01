# IPL Match Data Analysis Pipeline

An end-to-end data engineering and analytics pipeline built on 15+ years of IPL data (260,000+ delivery records across 1,090 matches).

## What This Project Does

Raw IPL CSV files → Python cleaning → MySQL database → SQL analytics → Charts

This pipeline answers real cricket questions using data:
- Which team has the highest win rate?
- Who are the top run-scorers of all time?
- Does winning the toss actually help you win?
- Which bowlers are the most economical?

## Project Structure

```
ipl_pipeline/
├── data/
│   └── raw/
│       ├── matches.csv          # Match-level data (1 row = 1 match)
│       └── deliveries.csv       # Ball-by-ball data (1 row = 1 delivery)
├── src/
│   ├── ingest.py                # Load CSVs into MySQL via SQLAlchemy
│   ├── clean.py                 # Clean data + feature engineering
│   ├── analyze.py               # Run all SQL analytics queries
│   └── visualize.py             # Generate matplotlib charts
├── sql/
│   └── analytics.sql            # All SQL queries (standalone)
├── charts/
│   ├── 1_team_wins.png
│   ├── 2_top_run_scorers.png
│   ├── 3_toss_win_correlation.png
│   └── 4_bowler_economy.png
├── requirements.txt
└── README.md
```

## Tech Stack

| Tool | Purpose |
|---|---|
| Python | Core pipeline language |
| Pandas | Data loading, cleaning, transformation |
| SQLAlchemy | Python to MySQL bridge (ORM) |
| MySQL | Structured data storage and querying |
| Matplotlib | Data visualization / charts |

## Setup Instructions

### 1. Get the Data
Download from Kaggle: https://www.kaggle.com/datasets/patrickb1912/ipl-complete-dataset-20082020

Place `matches.csv` and `deliveries.csv` into `data/raw/`

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Create MySQL Database
Open MySQL Workbench and run:
```sql
CREATE DATABASE ipl_db;
```

### 4. Update DB Password
In all files inside `src/`, update this line with your MySQL password:
```python
DB_URL = "mysql+pymysql://root:yourpassword@localhost:3306/ipl_db"
```

### 5. Run the Pipeline
```bash
python src/ingest.py      # Step 1: Load raw CSVs into MySQL
python src/clean.py       # Step 2: Clean + engineer features
python src/analyze.py     # Step 3: Run SQL analytics
python src/visualize.py   # Step 4: Generate charts
```

## Data Cleaning

The `clean.py` script performs:
- Drops rows with missing winner, result, or team info
- Fills optional fields (city, venue, player of match)
- Removes super over deliveries (inning > 2)
- Engineers 6 new features:

| Feature | Description |
|---|---|
| `is_toss_winner_match_winner` | 1 if toss winner also won match |
| `win_margin_category` | close / comfortable / dominant |
| `is_boundary` | 1 if batsman scored 4 or 6 |
| `is_four` | 1 if batsman scored 4 |
| `is_six` | 1 if batsman scored 6 |
| `is_wicket` | 1 if a wicket fell on that ball |

## SQL Queries

All queries are in `sql/analytics.sql`. Key techniques used:

| Query | SQL Concept |
|---|---|
| Team win rates | GROUP BY, ORDER BY |
| Top run scorers | SUM, COUNT, calculated columns |
| Bowler economy | HAVING (filter after grouping) |
| Toss correlation | SUM on engineered feature |
| Win margin | CASE WHEN classification |
| Top scorers per season | JOIN (matches + deliveries) |

## Key Findings

- **Mumbai Indians** are the most successful IPL team (144 wins)
- **Virat Kohli** is the all-time top scorer with 8,004 runs
- Teams that **choose to field** after winning toss win 53.86% of matches vs 45.38% when batting
- **Anil Kumble** has the best economy rate among bowlers with 300+ balls (6.65)
- **AB de Villiers** has won the most Player of the Match awards (25)

## Charts

![Team Wins](charts/1_team_wins.png)
![Top Run Scorers](charts/2_top_run_scorers.png)
![Toss Correlation](charts/3_toss_win_correlation.png)
![Bowler Economy](charts/4_bowler_economy.png)
