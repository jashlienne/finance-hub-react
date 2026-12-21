import { cn } from "@/utils/cn";

export function Card({ className, children }: { className?: string; children: React.ReactNode }) {
  return <div className={cn("rounded-2xl border border-slate-200 bg-white shadow-sm", className)}>{children}</div>;
}

export function PageHeader({ title, subtitle, actions }: { title: string; subtitle?: string; actions?: React.ReactNode }) {
  return (
    <div className="mb-6 flex flex-wrap items-start justify-between gap-3">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">{title}</h1>
        {subtitle && <p className="mt-1 max-w-2xl text-sm text-slate-500">{subtitle}</p>}
      </div>
      <div className="flex flex-wrap gap-2">{actions}</div>
    </div>
  );
}

type BtnProps = React.ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "soft" | "danger" };
export function Button({ variant = "soft", className, ...p }: BtnProps) {
  const v = { primary: "bg-brand-600 text-white hover:bg-brand-700", soft: "bg-white text-slate-700 border border-slate-200 hover:bg-slate-100", danger: "bg-red-600 text-white hover:bg-red-700" }[variant];
  return <button {...p} className={cn("rounded-xl px-3.5 py-2 text-xs font-bold transition disabled:opacity-50", v, className)} />;
}

export function StatTile({ label, value, hint, tone }: { label: string; value: string; hint?: string; tone?: "good" | "bad" }) {
  return (
    <Card className="p-4">
      <p className="text-[11px] font-bold uppercase tracking-wide text-slate-400">{label}</p>
      <p className={cn("mt-1 font-mono text-xl font-bold", tone === "bad" && "text-red-600", tone === "good" && "text-emerald-600")}>{value}</p>
      {hint && <p className="mt-1 text-xs text-slate-400">{hint}</p>}
    </Card>
  );
}

const TONES: Record<string, string> = {
  MATCHED: "bg-emerald-50 text-emerald-700", MATCHED_PROFITABLE: "bg-emerald-50 text-emerald-700", PAID: "bg-emerald-50 text-emerald-700",
  APPROVED: "bg-emerald-50 text-emerald-700", DELIVERED: "bg-emerald-50 text-emerald-700",
  AMOUNT_MISMATCH: "bg-red-50 text-red-700", SURCHARGE_ALERT: "bg-red-50 text-red-700", UNMATCHED_IN_DB: "bg-red-50 text-red-700",
  MATCHED_SUBSIDIZED: "bg-amber-50 text-amber-700", PENDING_SETTLEMENT: "bg-amber-50 text-amber-700", WAITING_APPROVAL: "bg-amber-50 text-amber-700", UNPAID: "bg-slate-100 text-slate-600",
};
export function StatusBadge({ status, label }: { status: string; label?: string }) {
  return <span className={cn("inline-block rounded-full px-2.5 py-0.5 text-[11px] font-bold", TONES[status] ?? "bg-slate-100 text-slate-600")}>{label ?? status.replace(/_/g, " ")}</span>;
}

export function EmptyState({ title, hint }: { title: string; hint?: string }) {
  return <div className="p-10 text-center"><p className="font-bold text-slate-700">{title}</p>{hint && <p className="mt-1 text-sm text-slate-400">{hint}</p>}</div>;
}

export type Column<T> = { key: string; header: string; align?: "right"; render: (row: T) => React.ReactNode };
export function DataTable<T>({ columns, rows, rowKey, empty }: { columns: Column<T>[]; rows: T[]; rowKey: (r: T) => string; empty?: string }) {
  if (!rows.length) return <EmptyState title={empty ?? "Nothing here yet"} />;
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-slate-100 text-[11px] uppercase tracking-wide text-slate-400">
          <tr>{columns.map((c) => <th key={c.key} className={cn("px-4 py-3 font-bold", c.align === "right" && "text-right")}>{c.header}</th>)}</tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {rows.map((r) => (
            <tr key={rowKey(r)} className="hover:bg-slate-50">
              {columns.map((c) => <td key={c.key} className={cn("px-4 py-3", c.align === "right" && "text-right font-mono")}>{c.render(r)}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function Modal({ title, onClose, children }: { title: string; onClose: () => void; children: React.ReactNode }) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4" role="dialog" aria-modal="true" onClick={onClose}>
      <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl" onClick={(e) => e.stopPropagation()}>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-extrabold">{title}</h2>
          <button onClick={onClose} aria-label="Close" className="text-slate-400 hover:text-slate-700">✕</button>
        </div>
        {children}
      </div>
    </div>
  );
}

export function Toast({ message }: { message: string }) {
  return <div className="fixed bottom-5 right-5 z-50 rounded-xl bg-slate-900 px-4 py-3 text-sm font-semibold text-white shadow-lg">{message}</div>;
}
