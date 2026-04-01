-- ============================================================
-- IPL Data Analysis Pipeline
-- analytics.sql — All SQL queries used in this project
-- Run these directly in MySQL Workbench on ipl_db database
-- ============================================================


-- ── 1. TEAM WIN RATES ─────────────────────────────────────
-- Uses: GROUP BY, ORDER BY
-- Finds which teams won the most matches across all seasons

SELECT
    winner AS team,
    COUNT(*) AS wins
FROM matches_clean
GROUP BY winner
ORDER BY wins DESC
LIMIT 10;


-- ── 2. TOP 10 RUN SCORERS (ALL TIME) ──────────────────────
-- Uses: SUM, COUNT, GROUP BY, calculated column (strike rate)
-- Finds batsmen with most runs, boundaries and strike rate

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
LIMIT 10;


-- ── 3. BEST BOWLER ECONOMY RATES ──────────────────────────
-- Uses: GROUP BY, HAVING (filter after grouping), calculated economy
-- Only includes bowlers with 300+ balls (min qualification)

SELECT
    bowler,
    COUNT(*)                                    AS balls_bowled,
    SUM(total_runs)                             AS runs_conceded,
    SUM(is_wicket)                              AS wickets,
    ROUND(SUM(total_runs) * 6.0 / COUNT(*), 2) AS economy_rate
FROM deliveries_clean
GROUP BY bowler
HAVING balls_bowled >= 300
ORDER BY economy_rate ASC
LIMIT 10;


-- ── 4. TOSS-TO-WIN CORRELATION BY SEASON ──────────────────
-- Uses: SUM on engineered feature, GROUP BY season
-- Checks: does winning the toss help win the match?

SELECT
    season,
    COUNT(*) AS total_matches,
    SUM(is_toss_winner_match_winner) AS toss_winner_won,
    ROUND(
        SUM(is_toss_winner_match_winner) * 100.0 / COUNT(*), 2
    ) AS toss_win_pct
FROM matches_clean
GROUP BY season
ORDER BY season;


-- ── 5. TOSS DECISION IMPACT ───────────────────────────────
-- Uses: GROUP BY toss_decision
-- Compares: choosing to bat vs choosing to field after toss

SELECT
    toss_decision,
    COUNT(*) AS total_matches,
    SUM(is_toss_winner_match_winner) AS toss_winner_won,
    ROUND(
        SUM(is_toss_winner_match_winner) * 100.0 / COUNT(*), 2
    ) AS win_pct
FROM matches_clean
GROUP BY toss_decision;


-- ── 6a. WIN MARGIN BY RUNS (CASE statement) ───────────────
-- Uses: CASE WHEN to classify margin into categories
-- Engineered feature: close / comfortable / dominant

SELECT
    CASE
        WHEN result_margin = 0   THEN 'Won by wickets'
        WHEN result_margin <= 10 THEN 'Close (1-10 runs)'
        WHEN result_margin <= 40 THEN 'Comfortable (11-40 runs)'
        ELSE 'Dominant (40+ runs)'
    END AS margin_category,
    COUNT(*) AS matches
FROM matches_clean
WHERE result_margin IS NOT NULL
GROUP BY margin_category
ORDER BY matches DESC;


-- ── 7. TOP RUN SCORERS PER SEASON (JOIN) ──────────────────
-- Uses: JOIN between matches and deliveries tables
-- Combines: match-level season info + ball-level run data

SELECT
    m.season,
    d.batsman,
    SUM(d.batsman_runs) AS total_runs
FROM deliveries_clean d
JOIN matches_clean m ON d.match_id = m.id
GROUP BY m.season, d.batsman
ORDER BY m.season ASC, total_runs DESC;


-- ── 8. MOST PLAYER OF THE MATCH AWARDS ────────────────────
-- Uses: GROUP BY, WHERE to exclude non-awarded matches

SELECT
    player_of_match,
    COUNT(*) AS awards
FROM matches_clean
WHERE player_of_match != 'Not Awarded'
GROUP BY player_of_match
ORDER BY awards DESC
LIMIT 10;


-- ── 9. MATCHES PER SEASON ─────────────────────────────────
-- Uses: GROUP BY season
-- Shows growth of IPL from 2008 to 2024

SELECT
    season,
    COUNT(*) AS total_matches
FROM matches_clean
GROUP BY season
ORDER BY season;


-- ── 10. MOST SIXES BY BATSMAN ─────────────────────────────
-- Uses: SUM on engineered is_six feature, HAVING

SELECT
    batsman,
    SUM(is_six) AS total_sixes
FROM deliveries_clean
GROUP BY batsman
HAVING total_sixes > 50
ORDER BY total_sixes DESC
LIMIT 10;
