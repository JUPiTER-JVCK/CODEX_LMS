-- title: Hundreds of long names under a single domain
-- severity: high
-- why: Name lookups pass nearly every firewall. Whoever wants to carry data out unseen writes them into the names.
-- do: Block the domain, isolate the machine, and estimate how much is gone: number of names times about 30 bytes.
SELECT who, zone, count(DISTINCT name) AS names, CAST(avg(length(name)) AS INTEGER) AS average_length,
       count(DISTINCT name) * 30 AS bytes_carried_out
FROM dns
GROUP BY who, zone, CAST(ts / 3600 AS INTEGER)
HAVING count(DISTINCT name) >= 50 AND avg(length(name)) >= 50
