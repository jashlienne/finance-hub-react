import { useState } from "react";
import { Guard } from "@/features/authentication/Guard";
import { useSession } from "@/context/SessionProvider";
import { Button, Card, DataTable, Modal, PageHeader, StatTile, StatusBadge } from "@/components/ui/ui";
import { formatMYR, humanize } from "@/utils/money";
import { financeApi } from "@/services/financeApi";
import { useAsync } from "@/hooks/useAsync";
import type { ExpenseRow } from "@/types/finance";

const CATEGORIES = ["MARKETING_ADS", "PACKAGING_SUBSIDY", "SOFTWARE_HOSTING", "SALARIES_WAGES", "OFFICE_KITCHEN_RENT", "CUSTOMER_REFUNDS", "MISC_OPEX"];

export function ExpensesPage() {
  return <Guard capability="view_transactions"><Body /></Guard>;
}

function Body() {
  const s = useSession();
  const { data, loading, reload } = useAsync(() => financeApi.expenses(), []);
  const [open, setOpen] = useState(false);
  const cols = [
    { key: "d", header: "Date", render: (r: ExpenseRow) => r.expense_date },
    { key: "t", header: "Expense", render: (r: ExpenseRow) => r.title },
    { key: "c", header: "Category", render: (r: ExpenseRow) => humanize(r.category) },
    { key: "a", header: "Amount", align: "right" as const, render: (r: ExpenseRow) => formatMYR(r.amount) },
    { key: "s", header: "Status", render: (r: ExpenseRow) => <StatusBadge status={r.status} /> },
  ];
  return (
    <>
      <PageHeader title="Expenses (OPEX)" subtitle="Running costs. Finance staff add them; the boss approves. A wrong entry is voided, never deleted."
        actions={s.can("record_expense") ? <Button variant="primary" onClick={() => setOpen(true)}>+ Add expense</Button> : null} />
      <div className="mb-5 grid grid-cols-2 gap-3 lg:grid-cols-4">
        <StatTile label="Total OPEX" value={formatMYR(data?.summary.total)} />
        <StatTile label="Recurring" value={formatMYR(data?.summary.recurring_total)} />
        {data?.summary.by_category.slice(0, 2).map((c) => <StatTile key={c.category} label={humanize(c.category)} value={formatMYR(c.total)} />)}
      </div>
      <Card>{loading && !data ? <p className="p-6 text-sm text-slate-400">Loading…</p> : <DataTable columns={cols} rows={data?.results ?? []} rowKey={(r) => r.id} empty="No expenses yet" />}</Card>
      {open && <AddExpense onClose={() => setOpen(false)} onSaved={reload} />}
    </>
  );
}

function AddExpense({ onClose, onSaved }: { onClose: () => void; onSaved: () => void }) {
  const [f, setF] = useState({ expense_date: new Date().toISOString().slice(0, 10), category: CATEGORIES[0], title: "", amount: "", payment_method: "Corporate Bank", is_recurring: false });
  const [err, setErr] = useState("");
  const input = "w-full rounded-xl border border-slate-200 px-3 py-2 text-sm";
  const save = async () => { try { await financeApi.addExpense(f); onSaved(); onClose(); } catch (e: any) { setErr(e.message); } };
  return (
    <Modal title="Add expense" onClose={onClose}>
      <div className="space-y-3">
        <input className={input} type="date" value={f.expense_date} onChange={(e) => setF({ ...f, expense_date: e.target.value })} />
        <select className={input} value={f.category} onChange={(e) => setF({ ...f, category: e.target.value })}>{CATEGORIES.map((c) => <option key={c} value={c}>{humanize(c)}</option>)}</select>
        <input className={input} placeholder="What was it for?" value={f.title} onChange={(e) => setF({ ...f, title: e.target.value })} />
        <input className={input} inputMode="decimal" placeholder="Amount (RM)" value={f.amount} onChange={(e) => setF({ ...f, amount: e.target.value })} />
        <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={f.is_recurring} onChange={(e) => setF({ ...f, is_recurring: e.target.checked })} />Recurring every month</label>
        {err && <p className="text-sm text-red-600">{err}</p>}
        <div className="flex justify-end gap-2"><Button onClick={onClose}>Cancel</Button><Button variant="primary" disabled={!f.title || !Number(f.amount)} onClick={save}>Save</Button></div>
      </div>
    </Modal>
  );
}
