-- init-db.sql — PostgreSQL extensions and baseline configuration
-- Executed on first database initialization via docker-entrypoint-initdb.d

-- Extensions for monitoring, UUID generation, and cryptography
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Configure pg_stat_statements
ALTER SYSTEM SET pg_stat_statements.track = 'all';
ALTER SYSTEM SET pg_stat_statements.max = 10000;

-- Default statement timeout (5 minutes — long enough for RCA reports)
ALTER SYSTEM SET statement_timeout = '5min';

-- Idle connection timeout (10 minutes)
ALTER SYSTEM SET idle_in_transaction_session_timeout = '10min';
