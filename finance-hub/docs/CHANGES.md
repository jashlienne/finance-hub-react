# Changes: expense (OPEX) categories

What changed, and what you must do after pulling it.

## New
- `expenses/taxonomy.py`: the default two-level category list (8 categories, 28 subcategories). Salaries and customer refunds are deliberately not in it.
- `CostCategory` table: the boss-managed list. Codes never change and are never deleted; a category is switched off instead.
- `Vendor` table: who we pay (name, individual or company, default subcategory). No bank details yet.
- New fields on `Expense`: `subcategory`, `cost_type` (FIXED / VARIABLE / ONE_OFF), `vendor`, `department`, `service_start` / `service_end`, `invoice_number`, `tax_amount`.
- Rules in `expenses/domain.py`: category pair check, cost-type check, service period check (at most 36 months), tax check, `allocate_by_month` (a bill spread over the months it covers; cents go to the last month), `monthly_by_category`.
- `ExpenseService`: `record` (validates everything above), `monthly_costs`, `create_vendor`, `categories`, `add_category`, `rename_category`, `set_category_active`. Changing the list needs `MANAGE_SETTINGS` (boss only).
- API: `GET expenses/categories/`, `GET expenses/monthly-costs/`, `GET/POST expenses/vendors/`; `POST expenses/` now takes `category` + `subcategory` and the new optional fields.
- `python manage.py seed_expense_categories`: loads the default list; safe to run again and never overwrites a name or on/off state the boss has set.
- Client: the Add expense form picks a category and a subcategory, a cost type and an optional service period; the list shows both.

## Removed
- The `ExpenseCategory` enum (7 fixed categories). Old values map to: MARKETING_ADS to SALES_MARKETING / ADVERTISING, PACKAGING_SUBSIDY to PLATFORM_OPERATIONS / PACKAGING_SUBSIDY, SOFTWARE_HOSTING to TECHNOLOGY / CLOUD_HOSTING, OFFICE_KITCHEN_RENT to PREMISES / RENT, MISC_OPEX to OTHER / MISCELLANEOUS. SALARIES_WAGES goes to the payroll module; CUSTOMER_REFUNDS goes to Refunds.
- If you already have expense rows from the old version, migrate them with the mapping above before switching on the new validation.

## After pulling
1. `python manage.py makemigrations` and commit the migrations (they are not pre-generated).
2. Migrate, then `python manage.py seed_expense_categories`.
3. Re-run `db/post_migrate/lock_ledger_tables.sql` as usual (no new locked tables in this change).
4. Client: `npm run export-mock` was already re-run, so mock mode shows the new categories.

## Tests
- 66 rule tests (`python3 run_pure_tests.py`), no database.
- 7 database tests (`pytest apps/finance/expenses/tests/dbtest_services.py`): seeding, approval flow, vendors, category changes, API. Checked on SQLite; run them once on PostgreSQL too.
