import { Link } from "react-router-dom";
import { useLocation } from "react-router-dom";
import { useState } from "react";
import { cn } from "@/utils/cn";
import { USE_MOCK, useSession, type FinanceRole } from "@/context/SessionProvider";
import type { NavGroup } from "@/components/layout/navigation";

const ROLE_LABELS: Record<string, string> = { superadmin: "Boss (superadmin)", finance_staff: "Finance staff", auditor: "Auditor", it_admin: "IT admin", sales_manager: "Sales manager", sales_rep: "Sales rep", partner: "Partner", system: "System" };

export function ModuleShell({ title, nav, children }: { title: string; nav: NavGroup[]; children: React.ReactNode }) {
  const path = useLocation().pathname;
  const s = useSession();
  const [open, setOpen] = useState(false);
  const [collapsed, setCollapsed] = useState<Record<string, boolean>>({});

  const groups = nav.map((g) => ({ ...g, items: g.items.filter((i) => s.can(i.capability)) })).filter((g) => g.items.length);

  const sidebar = (
    <nav className="flex h-full w-64 flex-col gap-1 overflow-y-auto border-r border-slate-200 bg-white p-4">
      <div className="mb-4 flex items-center gap-2 px-2">
        <span className="grid h-9 w-9 place-items-center rounded-xl bg-brand-500 font-extrabold text-white">M</span>
        <div><p className="text-sm font-extrabold leading-tight">{title}</p><p className="text-[11px] text-slate-400">Internal hub</p></div>
      </div>
      {groups.map((g) => (
        <div key={g.id} className="mb-2">
          <button className="flex w-full items-center justify-between px-2 py-1 text-[11px] font-bold uppercase tracking-wide text-slate-400"
            onClick={() => setCollapsed((c) => ({ ...c, [g.id]: !c[g.id] }))} aria-expanded={!collapsed[g.id]}>
            {g.label}<span>{collapsed[g.id] ? "▸" : "▾"}</span>
          </button>
          {!collapsed[g.id] && g.items.map((i) => {
            const active = i.href === "/finance" ? path === i.href : path.startsWith(i.href);
            return (
              <Link key={i.href} to={i.href} onClick={() => setOpen(false)}
                className={cn("flex items-center gap-2 rounded-xl px-3 py-2 text-sm font-semibold", active ? "bg-brand-50 text-brand-700" : "text-slate-600 hover:bg-slate-100")}>
                <span aria-hidden>{i.icon}</span><span className="flex-1">{i.label}</span>
                {i.status === "soon" && <span className="rounded-full bg-slate-100 px-2 text-[10px] font-bold text-slate-400">soon</span>}
              </Link>
            );
          })}
        </div>
      ))}
    </nav>
  );

  return (
    <div className="flex min-h-screen">
      <div className="hidden lg:block">{sidebar}</div>
      {open && <div className="fixed inset-0 z-40 flex bg-slate-900/40 lg:hidden" onClick={() => setOpen(false)}><div onClick={(e) => e.stopPropagation()}>{sidebar}</div></div>}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center justify-between gap-3 border-b border-slate-200 bg-white px-4 py-3">
          <button className="rounded-lg border px-2 py-1 lg:hidden" onClick={() => setOpen(true)} aria-label="Open menu">☰</button>
          <p className="text-sm text-slate-400">{s.email}</p>
          <div className="flex items-center gap-2">
            {USE_MOCK ? (
              <label className="flex items-center gap-2 text-xs font-bold text-slate-500">View as
                <select className="rounded-lg border border-slate-200 px-2 py-1" value={s.mockRole} onChange={(e) => s.setMockRole(e.target.value as FinanceRole)}>
                  {Object.keys(ROLE_LABELS).map((r) => <option key={r} value={r}>{ROLE_LABELS[r]}</option>)}
                </select>
              </label>
            ) : <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-bold">{ROLE_LABELS[s.role ?? ""] ?? "No access"}</span>}
          </div>
        </header>
        <main className="mx-auto w-full max-w-7xl flex-1 p-4 sm:p-6">{children}</main>
      </div>
    </div>
  );
}
