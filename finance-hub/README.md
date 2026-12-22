# Mak Finance Hub

Finance module of the Mak-Online internal hub. Django 5.2 + DRF 3.15 + PostgreSQL 17 server, React + Vite + TypeScript client.

```
mak-finance-hub/
  server/
    apps/platform/   core, accounts, audit   -> SHARED with CRM and ITSM (written once)
    apps/finance/    hub, orders, reconciliation, payouts, expenses, reports,
                     approvals, ledger, refunds, commission, partners, payments
    config/          settings (base/dev/prod), urls, celery
    scripts/         export_roles.py, export_mock_data.py  (keep the UI in sync with the server)
  client/          React app (src/pages, features, components, services)
  db/                roles + lock-ledger SQL
  docs/              ARCHITECTURE.md, REUSE_WITH_CRM.md
```

## 1. Check the rules (no database needed)
```bash
cd server
python run_pure_tests.py       # 48 tests: order maths, reconciliation, payouts, access rules
```

## 2. See the UI without the server (design review)
```bash
cd client
cp .env.local.example .env.local      # VITE_USE_MOCK=1 is already set
npm install
npm run dev                            # http://localhost:3000  -> use "View as" in the top bar
```

## 3. Run the real server (WSL, Ubuntu 24.04, PostgreSQL 17)
```bash
sudo -u postgres createdb mak_finance
sudo -u postgres psql -f db/init/01_roles.sql        # change the passwords first
cp .env.example .env                                  # fill in secrets; never commit .env
cd server
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements/dev.txt
export $(grep -v '^#' ../.env | xargs)
python manage.py makemigrations
DATABASE_URL=$MIGRATOR_DATABASE_URL python manage.py migrate
sudo -u postgres psql -d mak_finance -f ../db/post_migrate/lock_ledger_tables.sql
python manage.py seed_expense_categories              # default expense categories (safe to run again)
python manage.py createsuperuser                      # a Django superuser = boss
python manage.py runserver
```
Then set `VITE_USE_MOCK=0` in `client/.env.local` and restart `npm run dev`.

Migrations are not pre-generated: run `makemigrations` once and commit them.
