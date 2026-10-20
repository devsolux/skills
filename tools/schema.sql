-- skills.db schema, version 1. PRAGMA user_version = 1; PRAGMA application_id = 1095977811 (0x41534B53, "ASKS").
-- Written by ./collection.sh db from the canonical Markdown skills; never edited by hand.
-- A consumer compares every sqlite_master.sql entry with these statements after collapsing whitespace.
-- Pure DDL: pragmas are set by the builder. Single-quoted literals only (SQLITE_DQS=0 builds).
-- These CHECK constraints are the single home of the header limits shared with the Agents consumer.

CREATE TABLE manifest (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  schema_version INTEGER NOT NULL CHECK (schema_version = 1),
  format TEXT NOT NULL CHECK (format = 'single-file-agent-skills'),
  collection_version TEXT NOT NULL,
  updated TEXT NOT NULL CHECK (updated GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
  upstream_repository TEXT NOT NULL CHECK (upstream_repository = 'devsolux/skills'),
  upstream_commit TEXT CHECK (upstream_commit IS NULL
    OR (length(upstream_commit) = 40 AND upstream_commit NOT GLOB '*[^0-9a-f]*')),
  build_dirty INTEGER NOT NULL CHECK (build_dirty IN (0, 1)),
  skill_count INTEGER NOT NULL CHECK (skill_count >= 1),
  category_count INTEGER NOT NULL CHECK (category_count >= 1),
  relation_pair_count INTEGER NOT NULL CHECK (relation_pair_count >= 0),
  resource_count INTEGER NOT NULL CHECK (resource_count >= 0),
  content_digest TEXT NOT NULL CHECK (length(content_digest) = 64 AND content_digest NOT GLOB '*[^0-9a-f]*'),
  builder TEXT NOT NULL,
  sqlite_version TEXT NOT NULL
) STRICT;

CREATE TABLE category (
  name TEXT PRIMARY KEY CHECK (length(name) BETWEEN 1 AND 64 AND name NOT GLOB '*[^a-z0-9-]*'),
  prefix TEXT NOT NULL UNIQUE CHECK (prefix = name || '-'),
  skill_count INTEGER NOT NULL CHECK (skill_count >= 1)
) STRICT, WITHOUT ROWID;

CREATE TABLE skill (
  id TEXT PRIMARY KEY CHECK (length(id) BETWEEN 1 AND 64 AND id NOT GLOB '*[^a-z0-9-]*'),
  category TEXT NOT NULL REFERENCES category(name),
  display_name TEXT NOT NULL CHECK (length(display_name) BETWEEN 1 AND 512),
  description TEXT NOT NULL CHECK (length(description) BETWEEN 1 AND 1024),
  relations TEXT NOT NULL CHECK (length(relations) <= 32768),
  updated TEXT NOT NULL CHECK (updated GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
  color TEXT NOT NULL CHECK (color GLOB '#[0-9A-F][0-9A-F][0-9A-F][0-9A-F][0-9A-F][0-9A-F]'),
  vibe TEXT NOT NULL CHECK (length(vibe) BETWEEN 1 AND 2048),
  source_file TEXT NOT NULL UNIQUE CHECK (source_file = category || '/' || id || '.md'),
  bytes INTEGER NOT NULL CHECK (bytes BETWEEN 1 AND 4194304),
  sha256 TEXT NOT NULL CHECK (length(sha256) = 64 AND sha256 NOT GLOB '*[^0-9a-f]*'),
  embedded_resource_count INTEGER NOT NULL CHECK (embedded_resource_count >= 0),
  instructions_sha256 TEXT NOT NULL CHECK (length(instructions_sha256) = 64 AND instructions_sha256 NOT GLOB '*[^0-9a-f]*'),
  CHECK (substr(id, 1, length(category) + 1) = category || '-')
) STRICT, WITHOUT ROWID;

CREATE INDEX skill_by_category ON skill (category, id);

CREATE TABLE skill_body (
  skill_id TEXT PRIMARY KEY REFERENCES skill(id),
  raw BLOB NOT NULL
) STRICT;

CREATE TABLE relation (
  a TEXT NOT NULL REFERENCES skill(id),
  b TEXT NOT NULL REFERENCES skill(id),
  PRIMARY KEY (a, b),
  CHECK (a < b)
) STRICT, WITHOUT ROWID;

CREATE INDEX relation_by_b ON relation (b, a);

CREATE VIEW relation_edge (skill_id, related_id) AS
  SELECT a, b FROM relation UNION ALL SELECT b, a FROM relation;

-- resource rows index payloads that stay inside skill_body.raw. start_line is the first payload line and
-- end_line the last line before the closing fence (the framing newline line), 1-based, as the consumer reads them.
CREATE TABLE resource (
  skill_id TEXT NOT NULL REFERENCES skill(id),
  position INTEGER NOT NULL CHECK (position >= 1),
  path TEXT NOT NULL CHECK (length(path) BETWEEN 1 AND 512),
  bytes INTEGER NOT NULL CHECK (bytes >= 0),
  sha256 TEXT NOT NULL CHECK (length(sha256) = 64 AND sha256 NOT GLOB '*[^0-9a-f]*'),
  start_line INTEGER NOT NULL CHECK (start_line >= 1),
  end_line INTEGER NOT NULL CHECK (end_line >= start_line),
  PRIMARY KEY (skill_id, position)
) STRICT, WITHOUT ROWID;

CREATE UNIQUE INDEX resource_path_ci ON resource (skill_id, lower(path));
