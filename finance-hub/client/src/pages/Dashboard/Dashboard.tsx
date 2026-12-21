import { Link } from "react-router-dom";
import { useSession } from "@/context/SessionProvider";
import { Guard } from "@/features/authentication/Guard";
import { Card, PageHeader, StatTile } from "@/components/ui/ui";
import { formatMYR } from "@/utils/money";
import { financeApi } from "@/services/financeApi";
import { useAsync } from "@/hooks/useAsync";
import { cn } from "@/utils/cn";

export function Dashboard() {
  return <Guard capability="view_dashboard"><Body /></Guard>;
}

function Body() {
  const s = useSession();
  const profit = s.can("view_profit_and_cash");
  const { data, error, loading } = useAsync(() => financeApi.summary(profit), [profit]);
  const t = data?.totals ?? {};
  const m = (k: string) => formatMYR(t[k] as string);
  return (
    <>
      <PageHeader title="Dashboard" subtitle="Where every ringgit from the customer goes. Profit figures are visible to the boss only."
        actions={s.can("record_order") ? <Link to="/finance/orders" className="rounded-xl bg-brand-600 px-3.5 py-2 text-xs font-bold text-white">+ Record order</Link> : null} />
      {error && <p className="mb-4 rounded-xl bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      {loading && !data ? <p className="text-sm text-slate-400">Loading…</p> : (
        <>
          <div className="grid grid-cols-2 gap-3 lg:grid-cols-3 xl:grid-cols-6">
            <StatTile label="Gross sales (GMV)" value={m("gross_merchandise_value")} hint={`${t.total_orders} orders`} />
            <StatTile label="Owed to partners" value={m("partner_payables")} />
            <StatTile label="Delivery cost" value={m("delivery_cost")} />
            <StatTile label="TNG fees (MDR)" value={m("tng_mdr_total")} />
            {profit && <StatTile label="Platform revenue" value={m("platform_revenue")} />}
            {profit && <StatTile label="Net profit" value={m("net_profit")} hint={`${t.net_margin_pct}% margin`} tone={Number(t.net_profit) < 0 ? "bad" : "good"} />}
          </div>
          <h2 className="mb-3 mt-8 text-sm font-extrabold uppercase tracking-wide text-slate-400">Money flow</h2>
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            {data?.waterfall.map((g) => (
              <Card key={g.id} className="p-5">
                <h3 className="mb-3 text-sm font-extrabold">{g.title}</h3>
                {g.rows.map((r) => <div key={r.label} className="flex justify-between py-1 text-sm"><span className="text-slate-500">{r.label}</span><span className="font-mono">{formatMYR(r.value)}</span></div>)}
                <div className={cn("mt-3 flex justify-between border-t border-slate-100 pt-3 text-sm font-bold", Number(g.total.value) < 0 && "text-red-600")}>
                  <span>{g.total.label}</span><span className="font-mono">{formatMYR(g.total.value)}</span>
                </div>
              </Card>
            ))}
          </div>
        </>
      )}
    </>
  );
}
