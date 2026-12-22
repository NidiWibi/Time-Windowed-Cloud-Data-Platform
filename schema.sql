-- Jalankan sekali di Supabase SQL Editor (idempotent)
CREATE TABLE IF NOT EXISTS earthquake_events (
  event_id TEXT PRIMARY KEY, time_utc TIMESTAMPTZ NOT NULL, updated_utc TIMESTAMPTZ,
  date_utc DATE, hour_utc INT, day_of_week TEXT,
  magnitude DOUBLE PRECISION, magnitude_category TEXT,
  depth_km DOUBLE PRECISION, depth_category TEXT,
  latitude DOUBLE PRECISION, longitude DOUBLE PRECISION,
  place TEXT, region TEXT, significance INT, tsunami INT,
  alert TEXT, event_type TEXT, status TEXT, run_id TEXT
);
CREATE INDEX IF NOT EXISTS idx_eq_time ON earthquake_events(time_utc);
CREATE INDEX IF NOT EXISTS idx_eq_region ON earthquake_events(region);
CREATE INDEX IF NOT EXISTS idx_eq_mag ON earthquake_events(magnitude);

CREATE TABLE IF NOT EXISTS quarantine_events (
  window_start_utc TIMESTAMPTZ, window_end_utc TIMESTAMPTZ, row_no INT,
  run_id TEXT, event_id TEXT, reject_reason TEXT, raw_record JSONB,
  PRIMARY KEY (window_start_utc, window_end_utc, row_no)
);
CREATE TABLE IF NOT EXISTS summary_magnitude (
  magnitude_category TEXT PRIMARY KEY, event_count INT, avg_mag DOUBLE PRECISION,
  max_mag DOUBLE PRECISION, avg_sig DOUBLE PRECISION, tsunami_count INT);
CREATE TABLE IF NOT EXISTS summary_depth (
  depth_category TEXT PRIMARY KEY, event_count INT, avg_mag DOUBLE PRECISION,
  max_mag DOUBLE PRECISION, avg_sig DOUBLE PRECISION, tsunami_count INT);
CREATE TABLE IF NOT EXISTS summary_time (
  date_utc DATE, hour_utc INT, event_count INT, avg_mag DOUBLE PRECISION,
  max_mag DOUBLE PRECISION, avg_sig DOUBLE PRECISION, tsunami_count INT,
  PRIMARY KEY (date_utc, hour_utc));
CREATE TABLE IF NOT EXISTS summary_region (
  region TEXT PRIMARY KEY, event_count INT, avg_mag DOUBLE PRECISION,
  max_mag DOUBLE PRECISION, avg_sig DOUBLE PRECISION, tsunami_count INT);
CREATE TABLE IF NOT EXISTS pipeline_run_audit (
  run_id TEXT PRIMARY KEY, window_start_utc TIMESTAMPTZ, window_end_utc TIMESTAMPTZ,
  raw_count INT, clean_count INT, rejected_count INT,
  execution_duration_sec DOUBLE PRECISION, status TEXT, error_message TEXT,
  created_at TIMESTAMPTZ DEFAULT now());

-- Tutup akses REST publik Supabase; koneksi role postgres tetap bisa
ALTER TABLE earthquake_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE quarantine_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE summary_magnitude ENABLE ROW LEVEL SECURITY;
ALTER TABLE summary_depth ENABLE ROW LEVEL SECURITY;
ALTER TABLE summary_time ENABLE ROW LEVEL SECURITY;
ALTER TABLE summary_region ENABLE ROW LEVEL SECURITY;
ALTER TABLE pipeline_run_audit ENABLE ROW LEVEL SECURITY;
