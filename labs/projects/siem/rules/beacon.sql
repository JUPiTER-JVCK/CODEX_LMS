-- title: Calls to an address outside, as regular as a clock
-- severity: high
-- why: Malicious programs ask for orders at fixed intervals. People do not do anything every five minutes for eight hours.
-- do: Who does the address belong to? Which program makes the calls (lsof -i)? A programme for updates would also look like this, so ask before you act.
WITH gaps AS (
  SELECT orig, resp, port, sent, ts - lag(ts) OVER (PARTITION BY orig, resp, port ORDER BY ts) AS gap
  FROM conn
  WHERE resp NOT LIKE '10.%' AND NOT (proto = 'udp' AND port = 123)
)
SELECT orig AS who, resp || ':' || port AS calls, count(*) + 1 AS times, CAST(avg(gap) AS INTEGER) AS every_seconds,
       round(sqrt(avg(gap * gap) - avg(gap) * avg(gap)) / avg(gap), 3) AS irregularity
FROM gaps
WHERE gap IS NOT NULL
GROUP BY orig, resp, port
HAVING count(*) >= 20 AND sqrt(avg(gap * gap) - avg(gap) * avg(gap)) / avg(gap) < 0.2
