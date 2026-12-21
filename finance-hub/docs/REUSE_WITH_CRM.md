# What to build so nothing is written twice (CRM + Finance)

## Shared once (the platform layer, `backend/apps/platform/`)
| Piece | Where | CRM uses it for | Finance uses it for |
|---|---|---|---|
| User + per-module role | `platform/accounts` | same login, `ModuleRole(module="crm")` | `ModuleRole(module="finance")` |
| Capability policy + `require_capability` | `platform/core/policies.py`, `api/permissions.py` | CRM roles register their own map | `finance/hub/access.py` |
| BaseService (permission + audit) | `platform/core/services.py` | `CrmService(BaseService)` | `FinanceService` |
| Audit log (append-only) | `platform/audit` | who changed a lead | who approved a payout |
| Money/UUID/AppendOnly models, encrypted fields | `platform/core/models` | encrypted contact fields | encrypted bank/tax fields |
| Error -> HTTP mapping, login throttling, CSRF/session | `platform/core/api`, `accounts/api` | same | same |
| Frontend shell, UI kit, API client, session | `frontend/src/shared` | CRM nav only | finance nav only |

## Finance-only (build once, CRM never touches)
orders, reconciliation, payouts, expenses, reports, ledger, refunds, commission, approvals, partners, payments.

## Bridges (reference, do not copy)
- Sales commission needs deals won from CRM: finance reads CRM through a small read-only interface (`DealSource`), never by copying CRM tables.
- Partners (chefs/merchants) exist once. If CRM already has a company/contact table, make `Partner` point at it instead of duplicating names.

## Steps
1. Send me the CRM repo tree (`tree -L 3`, models list, how it does login/roles). I will map it onto the table above; I had to assume it is Django + Next.js.
2. Put the CRM and Finance in ONE Django project (modular monolith) so `apps/platform` is shared. If CRM is already deployed separately, move `apps/platform` into a small installable package both import.
3. If CRM already has its own User/role/audit: keep those and delete the platform copies, then adapt `policy_for` and `AuditService` (two small files) rather than running two user systems.
4. Next order: ITSM mounts at `api/v1/itsm/` and registers its own capability map the same way.
