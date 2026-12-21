-- Run AFTER migrations, as the table owner (mak_migrator or postgres):
--   psql -U postgres -d mak_finance -f db/post_migrate/lock_ledger_tables.sql
-- Defence in depth: even if app code has a bug, the app database user cannot
-- edit or delete ledger rows or audit history.

GRANT USAGE ON SCHEMA public TO mak_app, mak_readonly;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO mak_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO mak_app;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO mak_readonly;

REVOKE UPDATE, DELETE, TRUNCATE ON ledger_journalentry FROM mak_app;
REVOKE UPDATE, DELETE, TRUNCATE ON ledger_journalline  FROM mak_app;
REVOKE UPDATE, DELETE, TRUNCATE ON audit_auditlog       FROM mak_app;
REVOKE UPDATE, DELETE, TRUNCATE ON orders_ordersnapshot FROM mak_app;

-- New tables created later by migrations: re-run this file.
