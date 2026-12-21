import { Guard } from "@/features/authentication/Guard";
import { Card, DataTable, PageHeader, StatusBadge } from "@/components/ui/ui";
import { formatMYR } from "@/utils/money";
import { financeApi } from "@/services/financeApi";
import { useAsync } from "@/hooks/useAsync";
import type { Payable } from "@/types/finance";

export function PartnerPayables() {
  return <Guard capability="view_transactions"><Body /></Guard>;
}

function Body() {
  const { data, loading } = useAsync(() => financeApi.payables(), []);
  const cols = [
    { key: "p", header: "Partner", render: (r: Payable) => <b>{r.partner_name}</b> },
    { key: "n", header: "Orders", align: "right" as const, render: (r: Payable) => r.order_count },
    { key: "a", header: "Owed", align: "right" as const, render: (r: Payable) => formatMYR(r.amount) },
    { key: "s", header: "Can pay?", render: (r: Payable) => r.can_pay ? <StatusBadge status="APPROVED" label="Ready" /> : <StatusBadge status="WAITING_APPROVAL" label={r.hold_reason || "Held"} /> },
  ];
  return (
    <>
      <PageHeader title="Partner payouts" subtitle="What we owe each partner for unpaid orders. Payouts are prepared here and released by the boss after approval." />
      <Card>{loading && !data ? <p className="p-6 text-sm text-slate-400">Loading…</p> : <DataTable columns={cols} rows={data ?? []} rowKey={(r) => r.partner_id} empty="Nothing to pay" />}</Card>
    </>
  );
}
