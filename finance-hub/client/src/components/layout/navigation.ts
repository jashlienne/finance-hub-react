/** The finance module's navigation. ONE list: the sidebar, the quick actions and the "coming soon" pages all read it. */
export type NavItem = { label: string; href: string; icon: string; capability?: string; status: "ready" | "soon"; blurb?: string };
export type NavGroup = { id: string; label: string; items: NavItem[] };

export const financeNav: NavGroup[] = [
  { id: "overview", label: "Overview", items: [
    { label: "Dashboard", href: "/finance", icon: "📊", capability: "view_dashboard", status: "ready" } ] },
  { id: "in", label: "Money in", items: [
    { label: "Orders", href: "/finance/orders", icon: "🧾", capability: "view_transactions", status: "ready" },
    { label: "TNG settlements", href: "/finance/settlements/tng", icon: "💳", capability: "reconcile", status: "ready" },
    { label: "Refunds & disputes", href: "/finance/refunds", icon: "↩️", capability: "prepare_refund", status: "soon", blurb: "Prepare refunds; the boss approves." } ] },
  { id: "out", label: "Money out", items: [
    { label: "Partner payouts", href: "/finance/payouts/partners", icon: "🍳", capability: "view_transactions", status: "ready" },
    { label: "Delivery (Lalamove)", href: "/finance/delivery/lalamove", icon: "🛵", capability: "reconcile", status: "ready" },
    { label: "Expenses (OPEX)", href: "/finance/expenses", icon: "🧮", capability: "view_transactions", status: "ready" },
    { label: "Sales commission", href: "/finance/commission", icon: "🎯", capability: "manage_commission", status: "soon", blurb: "KPI-based commission statements for the sales team." } ] },
  { id: "controls", label: "Controls", items: [
    { label: "Approvals", href: "/finance/approvals", icon: "✅", capability: "approve", status: "ready", blurb: "Everything waiting for the boss: payouts, refunds, expenses." },
    { label: "Audit log", href: "/finance/audit", icon: "🔍", capability: "view_audit_log", status: "soon", blurb: "Who did what, when. Read-only." } ] },
  { id: "accounting", label: "Accounting", items: [
    { label: "Ledger & periods", href: "/finance/ledger", icon: "📒", capability: "view_ledger", status: "soon", blurb: "Journal entries and month-end close." },
    { label: "Reports", href: "/finance/reports", icon: "📈", capability: "run_operational_reports", status: "soon", blurb: "Operational and profit reports." } ] },
  { id: "admin", label: "Admin", items: [
    { label: "Users & access", href: "/finance/users", icon: "👥", capability: "manage_users", status: "soon", blurb: "Who can open Finance and with which role." },
    { label: "Settings", href: "/finance/settings", icon: "⚙️", capability: "manage_settings", status: "soon", blurb: "Commission rate, MDR, categories." } ] },
];

export const findNavItem = (href: string) => financeNav.flatMap((g) => g.items).find((i) => i.href === href);
