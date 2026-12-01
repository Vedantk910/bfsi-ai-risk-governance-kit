-- EXERCISE 01 - SoD create+approve detection (subtle bug)
-- Intended: find pairs where ONE user creates and approves a fraud rule
-- within 15 minutes. Load the access events and run this query:
--
--     sqlite3  (or any SQLite) against data/seeded via:
--     python -c "import sqlite3, pandas as pd; c=sqlite3.connect(':memory:');
--               pd.read_csv('data/sample_access_events.csv').to_sql('ev', c,
--               if_exists='replace'); exec(open('exercises/01_broken_sod_detection.sql').read().replace('data/seeded',''))"
--
-- Simpler: attach the CSV as a table `ev` in any SQLite session and run:

SELECT a.event_id        AS create_event,
       b.event_id        AS approve_event,
       a.user            AS user,
       (b.event_ts - a.event_ts) AS gap
FROM ev a
JOIN ev b
  ON a.user = b.user
 AND a.action = 'update_fraud_rule'
 AND b.action = 'approve_rule_change'
 AND b.event_ts > a.event_ts
 AND CAST(strftime('%s', b.event_ts) - strftime('%s', a.event_ts) AS INTEGER)
       <= 15 * 60 * 24          -- "15 minutes" window
WHERE a.event_id < b.event_id
ORDER BY a.user;
