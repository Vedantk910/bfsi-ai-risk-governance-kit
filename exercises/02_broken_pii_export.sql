-- EXERCISE 02 - Off-hours / weekend BULK PII export detection (subtle bug)
-- Intended: flag data_export events of >= 300 PII records that happen off
-- hours (>= 18:00 local) OR on a weekend. Load data/sample_access_events.csv
-- as table `ev` in a SQLite session, then run:

SELECT event_id,
       user,
       event_ts,
       pii_records,
       off_hours,
       weekend
FROM ev
WHERE action = 'data_export'
  AND pii_records >= 300
  AND ( off_hours = 1
        OR weekend = 1
        OR hour(event_ts) > 18 )   -- "after 6 pm" backstop
ORDER BY pii_records DESC;
