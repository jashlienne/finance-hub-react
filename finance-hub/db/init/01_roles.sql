-- With Docker this runs automatically. In WSL run it once by hand (see README).
-- Three database users, so a bug or leak in one place cannot do everything.
--   mak_app       : the Django app. Normal read/write, but NOT allowed to change the ledger or audit log.
--   mak_readonly  : reports, future ML and chatbot read access.
--   mak_migrator  : runs migrations (owner of tables).
-- Replace the passwords before any non-local use.

CREATE ROLE mak_migrator LOGIN PASSWORD 'change-me-migrator' CREATEDB;
CREATE ROLE mak_app      LOGIN PASSWORD 'change-me';
CREATE ROLE mak_readonly LOGIN PASSWORD 'change-me-readonly';

ALTER DATABASE mak_finance OWNER TO mak_migrator;
GRANT CONNECT ON DATABASE mak_finance TO mak_app, mak_readonly;
