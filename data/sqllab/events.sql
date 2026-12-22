-- One big table for the lessons about speed: 120,000 log lines from 2,000 users. No index except the primary key.
CREATE TABLE events (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, logged_at TEXT NOT NULL, kind TEXT NOT NULL, bytes INTEGER NOT NULL);
WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < 120000)
INSERT INTO events
SELECT i, 1 + (i * 7919 + i / 7) % 2000, strftime('%Y-%m-%d %H:%M:%S', '2026-01-01', '+' || (i * 65) || ' seconds'),
  CASE (i * 104729) % 20 WHEN 0 THEN 'error' WHEN 1 THEN 'login' WHEN 2 THEN 'login' WHEN 3 THEN 'upload' WHEN 4 THEN 'upload' WHEN 5 THEN 'upload' ELSE 'view' END,
  200 + (i * 48271) % 9973
FROM n;
