CREATE TABLE IF NOT EXISTS teams (
  id SERIAL PRIMARY KEY,
  name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
  id SERIAL PRIMARY KEY,
  username TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  team_id INT REFERENCES teams(id),
  is_admin BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS facilities (
  id SERIAL PRIMARY KEY,
  facility_id TEXT NOT NULL,
  group_name TEXT,
  spot TEXT,
  price NUMERIC,
  lowest_price NUMERIC,
  sold INT,
  left_count INT,
  all_total INT,
  base TEXT,
  team_id INT REFERENCES teams(id),
  loaded_at TIMESTAMP DEFAULT now()
);



-- 01_create_reports.sql
CREATE TABLE IF NOT EXISTS reports (
  id SERIAL PRIMARY KEY,
  team_id INTEGER NULL,           -- NULL = not assigned yet; 1 = Flex Rate; 2 = Events
  report_json JSONB NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  created_by INTEGER NULL
);

-- helpful index to fetch latest-per-team
CREATE INDEX IF NOT EXISTS idx_reports_team_created_at
  ON reports (team_id, created_at DESC);


-- Seed two teams
INSERT INTO teams (name)
SELECT 'Flex Rate' WHERE NOT EXISTS (SELECT 1 FROM teams WHERE name='Flex Rate');
INSERT INTO teams (name)
SELECT 'Events' WHERE NOT EXISTS (SELECT 1 FROM teams WHERE name='Events');

-- Seed admin user with password 'adminpass' if not exists
INSERT INTO users (username, password_hash, is_admin) 
VALUES ('admin', 'scrypt:32768:8:1$Ysi276uFGGUqAyLX$9972a2b09a810cd72d2cf8094d104eee8f14688b7b4cfb2ff3412475f900ae642978389ff0125ce641d92630ce728f5dfc6a8fee6d29ece398056fab67a63c12', true) 
ON CONFLICT (username) DO NOTHING;