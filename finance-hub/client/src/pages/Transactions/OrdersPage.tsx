import { useState } from "react";
import { Guard } from "@/features/authentication/Guard";
import { useSession } from "@/context/SessionProvider";
import { Button, Card, DataTable, PageHeader, StatusBadge } from "@/components/ui/ui";
import { formatMYR } from "@/utils/money";
import { financeApi } from "@/services/financeApi";
import { useAsync } from "@/hooks/useAsync";
import type { OrderRow } from "@/types/finance";
import { RecordOrderModal } from "@/features/transactions/RecordOrderModal";

export function OrdersPage() {
  return <Guard capability="view_transactions"><Body /></Guard>;
}

function Body() {
  const s = useSession();
  const profit = s.can("view_profit_and_cash");
  const [q, setQ] = useState("");
  const [modal, setModal] = useState(false);
  const { data, loading, reload } = useAsync(() => financeApi.orders(profit, q), [profit, q]);

  const cols = [
    { key: "ref", header: "Order", render: (r: OrderRow) => <span className="font-mono text-xs font-bold">{r.order_ref}</span> },
    { key: "partner", header: "Partner", render: (r: OrderRow) => r.partner_name },
    { key: "total", header: "Customer paid", align: "right" as const, render: (r: OrderRow) => formatMYR(r.total_amount) },
    { key: "share", header: "Partner share", align: "right" as const, render: (r: OrderRow) => formatMYR(r.partner_share) },
    { key: "ll", header: "Delivery cost", align: "right" as const, render: (r: OrderRow) => formatMYR(r.lalamove_cost) },
    { key: "mdr", header: "TNG fee", align: "right" as const, render: (r: OrderRow) => formatMYR(r.mdr_amount) },
    ...(profit ? [{ key: "net", header: "Net", align: "right" as const, render: (r: OrderRow) => formatMYR(r.platform_net) }] : []),
    { key: "tng", header: "TNG", render: (r: OrderRow) => <StatusBadge status={r.tng_status} /> },
    { key: "pay", header: "Payout", render: (r: OrderRow) => <StatusBadge status={r.payout_status} /> },
  ];
  return (
    <>
      <PageHeader title="Orders" subtitle="Every order with how its money splits."
        actions={<>
          {s.can("export_data") && <a href={financeApi.exportOrdersUrl} className="rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-bold">⬇ Export CSV</a>}
          {s.can("record_order") && <Button variant="primary" onClick={() => setModal(true)}>+ Record order</Button>}
        </>} />
      <Card>
        <div className="border-b border-slate-100 p-4"><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search order or partner" className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm sm:w-80" /></div>
        {loading && !data ? <p className="p-6 text-sm text-slate-400">Loading…</p> : <DataTable columns={cols} rows={data ?? []} rowKey={(r) => r.order_ref} empty="No orders found" />}
      </Card>
      {modal && <RecordOrderModal onClose={() => setModal(false)} onSaved={reload} />}
    </>
  );
}
