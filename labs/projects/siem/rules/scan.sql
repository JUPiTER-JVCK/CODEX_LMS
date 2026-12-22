-- title: One machine knocks on many doors that stay shut
-- severity: high
-- why: Whoever looks round in a strange network tries ports. People and programs that belong here know where they want to go.
-- do: Isolate the machine and ask its owner what is running on it. The monitoring also knocks on closed doors, but always on the same three.
SELECT orig AS who, count(DISTINCT resp || ':' || port) AS doors, count(DISTINCT resp) AS machines,
       CAST(max(ts) - min(ts) AS INTEGER) AS seconds
FROM conn
WHERE state IN ('REJ', 'S0')
GROUP BY orig, CAST(ts / 3600 AS INTEGER)
HAVING count(DISTINCT resp || ':' || port) >= 15
