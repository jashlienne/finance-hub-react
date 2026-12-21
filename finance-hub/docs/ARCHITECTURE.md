# Architecture

Layers (a request only goes downward):

    API view (thin)  ->  Service (permission, maker-checker, transaction, audit)
                     ->  Domain (pure Python, no Django, unit-tested)
                     ->  Repository  ->  Model (PostgreSQL)

## Rules that make it safe
- Permissions live in ONE file: `apps/finance/hub/access.py` (role -> capabilities). Services enforce it; the UI reads a JSON export of it.
- Finance staff never receive profit fields: the server removes them (`visible_summary`, `hide_profit`), the browser never decides.
- Orders are append-only snapshots (rates frozen at record time); what changes later (settlement, delivery cost, payout) lives in `OrderLifecycle`.
- Nothing is deleted: "purge" is archive, "delete expense" is void. Ledger, audit and order snapshots are also locked at database level (`db/post_migrate/lock_ledger_tables.sql`).
- Money is `Decimal` / NUMERIC(14,2) end to end; the API sends money as strings.
- Duplicate statement upload is refused (SHA-256 per provider). CSV export neutralises spreadsheet formulas.
- Production refuses to start with the plain-text field cipher. Keys belong in a secrets manager, never in git.

## One engine, many providers
`reconciliation/domain.py` has one `ReconciliationEngine`. TNG and Lalamove only differ by a parser (`statements/`) and a `ProviderRule`.
To add a provider: write both, register in `providers.py`. No other change; the UI needs one entry in `reconProviders.tsx`.

## One approval engine
`approvals` stores requests; each module registers what happens after a decision (`register_outcome_handler`): expenses, payouts today, refunds next.

## Frontend
- `modules/finance/definition.ts` is the one navigation list (categories, icons, capability, ready/soon).
- `modules/finance/api.ts` is the only place that fetches; mock mode swaps in generated demo data.
- `ReconciliationWorkbench` is one component for every provider.
- After changing `access.py` run `npm run export-roles`; after changing demo data / domain rules run `npm run export-mock`.
