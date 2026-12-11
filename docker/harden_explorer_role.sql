-- Limits the "explorer" database role (POSTGRES_EXPLORER_USER), which runs the
-- saved queries of the reports (django-sql-explorer), to what the reports need.
--
-- Run it as the database owner (POSTGRES_USER), after the migrations and
-- docker/create_views.sql, and again after a migration that adds a table that
-- a report should read:
--
--     psql -v ON_ERROR_STOP=1 -U <owner> <database> -f harden_explorer_role.sql
--
-- If the role has another name, replace "explorer" below.
--
-- It is safe to run more than once. What the role can do afterwards:
--   - SELECT on the insitu_* and picklists_* tables, except the ones with
--     personal data or activity logs, and on every view (the report views)
--   - SELECT on auth_user.id, first_name and last_name only (report 18 and the
--     views show who created a record), not on the password hashes or emails
--   - nothing on the sessions, permissions, admin log and explorer's own tables
--     (they hold the saved queries, the query log and the database credentials)
--   - only read-only transactions, no access to server files or programs

BEGIN;

-- Stop if "explorer" is the application's own user (POSTGRES_EXPLORER_USER =
-- POSTGRES_USER): the script would make the application read-only.
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'explorer') THEN
    RAISE EXCEPTION 'role "explorer" does not exist: create it first';
  END IF;
  IF current_user = 'explorer' OR EXISTS (
    SELECT 1
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'public' AND pg_get_userbyid(c.relowner) = 'explorer'
  ) THEN
    RAISE EXCEPTION 'role "explorer" owns the application tables: it is the application user. Use a separate role for the reports';
  END IF;
END
$$;

-- Every transaction of the role is read-only: even a statement that gets past
-- explorer's keyword blacklist cannot change anything.
ALTER ROLE explorer SET default_transaction_read_only = on;
ALTER ROLE explorer NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;

-- COPY ... TO/FROM PROGRAM / files, pg_read_file() and friends. REVOKE only
-- warns when the role was not granted.
REVOKE pg_read_server_files, pg_write_server_files, pg_execute_server_program
  FROM explorer;
REVOKE CREATE ON SCHEMA public FROM explorer;

-- Temporary tables: PostgreSQL grants them to PUBLIC by default. The owner
-- (the application) keeps them, being the owner.
DO $$
BEGIN
  EXECUTE format('REVOKE TEMPORARY ON DATABASE %I FROM PUBLIC', current_database());
  EXECUTE format('REVOKE TEMPORARY ON DATABASE %I FROM explorer', current_database());
END
$$;

DO $$
DECLARE
  rel record;
BEGIN
  -- Start from nothing...
  FOR rel IN
    SELECT c.relname
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'S')
  LOOP
    EXECUTE format('REVOKE ALL ON public.%I FROM explorer', rel.relname);
  END LOOP;

  -- ...then allow the data the reports are built from.
  FOR rel IN
    SELECT c.relname, c.relkind
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'public'
      AND (
        c.relkind IN ('v', 'm')  -- the report views (docker/create_views.sql)
        OR (
          c.relkind IN ('r', 'p')
          AND (c.relname LIKE 'insitu\_%' OR c.relname LIKE 'picklists\_%')
          AND c.relname NOT IN (
            'insitu_loggedaction',  -- who did what, when
            'insitu_userlog',
            'insitu_team',  -- teammates and pending requests
            'insitu_team_teammates',
            'insitu_team_requests'
          )
        )
      )
  LOOP
    EXECUTE format('GRANT SELECT ON public.%I TO explorer', rel.relname);
  END LOOP;
END
$$;

-- Who created a record, without the password hash, email or flags.
GRANT SELECT (id, first_name, last_name) ON public.auth_user TO explorer;

-- Tables created later (by migrations) are not readable until this script is
-- run again.
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON TABLES FROM explorer;

COMMIT;
