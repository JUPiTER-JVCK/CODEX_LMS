-- The fixture of the chapter "SQL and Relational Databases" (#sql): two sites, three devices, three inspections.
CREATE TABLE sites (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE devices (
  id INTEGER PRIMARY KEY,
  site_id INTEGER REFERENCES sites(id),
  kind TEXT NOT NULL,
  capacity INTEGER CHECK (capacity >= 0)
);
CREATE INDEX devices_site ON devices(site_id);
CREATE TABLE inspectors (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE inspections (
  device_id INTEGER NOT NULL REFERENCES devices(id),
  day TEXT NOT NULL,
  inspector_id INTEGER NOT NULL REFERENCES inspectors(id),
  finding TEXT NOT NULL,
  PRIMARY KEY (device_id, day)
);
INSERT INTO sites VALUES (1, 'East'), (2, 'West');
INSERT INTO devices VALUES (11, 1, 'Router', 8), (12, 1, 'Switch', 12), (13, NULL, 'Spare', NULL);
INSERT INTO inspectors VALUES (7, 'Ari'), (9, 'Sam');
INSERT INTO inspections VALUES (11, '2026-05-03', 7, 'Pass'), (11, '2026-05-07', 9, 'Repair'), (12, '2026-05-07', 7, 'Pass');
