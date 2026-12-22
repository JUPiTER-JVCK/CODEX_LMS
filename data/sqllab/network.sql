-- The practice database of the SQL lessons: two weeks in the life of a small network.
-- Everything is computed from row numbers, so every copy of the book holds exactly the same rows.
CREATE TABLE sites (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, city TEXT NOT NULL, opened TEXT NOT NULL);
INSERT INTO sites VALUES
  (1, 'East', 'Oslo', '2019-03-01'), (2, 'West', 'Bergen', '2020-06-15'),
  (3, 'North', 'Tromso', '2021-01-10'), (4, 'Harbour', 'Bergen', '2023-09-01');

CREATE TABLE staff (id INTEGER PRIMARY KEY, name TEXT NOT NULL, role TEXT NOT NULL, manager_id INTEGER REFERENCES staff(id));
INSERT INTO staff VALUES
  (1, 'Ingrid', 'Head of operations', NULL), (2, 'Ari', 'Team lead', 1), (3, 'Sam', 'Team lead', 1),
  (4, 'Noor', 'Technician', 2), (5, 'Leo', 'Technician', 2), (6, 'Mina', 'Technician', 3), (7, 'Tom', 'Apprentice', 4);

CREATE TABLE devices (id INTEGER PRIMARY KEY, site_id INTEGER REFERENCES sites(id), name TEXT NOT NULL UNIQUE,
  kind TEXT NOT NULL CHECK (kind IN ('router', 'switch', 'ap', 'spare')), price INTEGER NOT NULL, installed TEXT);
INSERT INTO devices VALUES
  (1, 1, 'east-rt1', 'router', 2400, '2019-03-02'), (2, 1, 'east-sw1', 'switch', 900, '2019-03-02'),
  (3, 1, 'east-ap1', 'ap', 320, '2022-05-11'),      (4, 1, 'east-ap2', 'ap', 320, '2022-05-11'),
  (5, 2, 'west-rt1', 'router', 2400, '2020-06-20'), (6, 2, 'west-sw1', 'switch', 900, '2020-06-20'),
  (7, 2, 'west-ap1', 'ap', 280, '2021-02-03'),      (8, 3, 'north-rt1', 'router', 1800, '2021-01-12'),
  (9, 3, 'north-sw1', 'switch', 650, '2021-01-12'), (10, 3, 'north-ap1', 'ap', 280, '2024-04-30'),
  (11, NULL, 'spare-rt9', 'spare', 1800, NULL),     (12, NULL, 'spare-ap9', 'spare', 280, NULL);

-- One reading an hour for 14 days from ten devices. North's router gets slower in the second week, and a few readings never arrived.
CREATE TABLE readings (device_id INTEGER NOT NULL REFERENCES devices(id), taken_at TEXT NOT NULL, latency_ms REAL, lost INTEGER NOT NULL, PRIMARY KEY (device_id, taken_at));
WITH RECURSIVE hour(h) AS (SELECT 0 UNION ALL SELECT h + 1 FROM hour WHERE h < 335)
INSERT INTO readings
SELECT d.id, strftime('%Y-%m-%d %H:00', '2026-03-02', '+' || h || ' hours'),
  CASE WHEN (h * 31 + d.id * 17) % 211 = 0 THEN NULL ELSE
    round((CASE d.kind WHEN 'router' THEN 9 WHEN 'switch' THEN 4 ELSE 14 END) + d.site_id * 2
      + ((h * 7919 + d.id * 10473) % 97) / 20.0
      + (CASE WHEN h % 24 BETWEEN 9 AND 16 AND (h / 24) % 7 < 5 THEN 6 ELSE 0 END)
      + (CASE WHEN d.id = 8 AND h > 168 THEN (h - 168) / 12.0 ELSE 0 END), 1) END,
  CASE WHEN (h * 13 + d.id * 29) % 37 = 0 THEN 1 + (h + d.id) % 3 ELSE 0 END
FROM hour, devices d
WHERE d.site_id IS NOT NULL AND NOT (d.id = 7 AND h BETWEEN 100 AND 111);

CREATE TABLE outages (id INTEGER PRIMARY KEY, device_id INTEGER NOT NULL REFERENCES devices(id), started TEXT NOT NULL, minutes INTEGER NOT NULL, cause TEXT);
INSERT INTO outages VALUES
  (1, 7, '2026-03-06 04:00', 720, 'power'), (2, 8, '2026-03-11 02:10', 35, 'link'), (3, 8, '2026-03-12 14:25', 50, 'link'),
  (4, 3, '2026-03-04 09:40', 12, 'config'), (5, 8, '2026-03-14 21:05', 95, 'hardware'), (6, 5, '2026-03-09 07:30', 8, NULL),
  (7, 4, '2026-03-13 11:15', 20, 'config'), (8, 2, '2026-03-15 23:50', 5, 'power');

CREATE TABLE tickets (id INTEGER PRIMARY KEY, device_id INTEGER REFERENCES devices(id), assignee_id INTEGER REFERENCES staff(id), opened TEXT NOT NULL, closed TEXT, priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 3));
INSERT INTO tickets VALUES
  (101, 7, 4, '2026-03-06', '2026-03-06', 1), (102, 8, 6, '2026-03-11', '2026-03-13', 2), (103, 8, 6, '2026-03-12', '2026-03-13', 1),
  (104, 3, 5, '2026-03-04', '2026-03-04', 3), (105, 8, NULL, '2026-03-14', NULL, 1), (106, 5, 4, '2026-03-09', '2026-03-10', 3),
  (107, 4, 5, '2026-03-13', NULL, 3), (108, NULL, 7, '2026-03-15', NULL, 2);
