/** The ONLY place the finance UI fetches data. VITE_USE_MOCK=1 swaps in the generated demo data. */
import { api } from "@/services/client";
import { USE_MOCK } from "@/context/SessionProvider";
import mock from "@/services/mock/mock-data.generated.json";
import type { ExpenseCategoriesResponse, ExpensesResponse, OrderRow, Partner, Payable, Preview, ReconResponse, SummaryResponse } from "@/types/finance";
import type { ApprovalRow } from "@/types/finance";

const M = mock as any;
const view = (canProfit: boolean) => (canProfit ? "boss" : "finance_staff");
const later = <T,>(v: T) => new Promise<T>((r) => setTimeout(() => r(v), 150));
const RATES = { commission: 0.1, mdr: 0.012 };   // mock-only: the real preview comes from the server

export const financeApi = {
  summary: (canProfit: boolean): Promise<SummaryResponse> => USE_MOCK ? later(M.summary[view(canProfit)]) : api("/finance/summary/"),
  orders: async (canProfit: boolean, q = ""): Promise<OrderRow[]> => {
    if (!USE_MOCK) return (await api<{ results: OrderRow[] }>(`/finance/orders/?q=${encodeURIComponent(q)}`)).results;
    const rows: OrderRow[] = M.orders[view(canProfit)];
    return later(rows.filter((r) => (r.order_ref + r.partner_name).toLowerCase().includes(q.toLowerCase())));
  },
  partners: async (): Promise<Partner[]> => USE_MOCK ? later(M.partners) : (await api<{ results: Partner[] }>("/finance/partners/")).results,
  preview: async (v: { food_subtotal: string; platform_fee: string; customer_delivery_fee: string }): Promise<Preview> => {
    if (!USE_MOCK) return api("/finance/orders/preview/", { method: "POST", json: v });
    const food = Number(v.food_subtotal) || 0, fee = Number(v.platform_fee) || 0, del = Number(v.customer_delivery_fee) || 0;
    const total = food + fee + del, comm = food * RATES.commission, mdr = total * RATES.mdr;
    return { total_amount: total.toFixed(2), commission_amount: comm.toFixed(2), partner_share: (food - comm).toFixed(2), mdr_amount: mdr.toFixed(2), delivery_margin: "0.00", platform_net: (comm + fee - mdr).toFixed(2) };
  },
  recordOrder: (v: Record<string, unknown>) => USE_MOCK ? later({ order_ref: "MAK-DEMO" }) : api("/finance/orders/record/", { method: "POST", json: v }),
  recon: (provider: string): Promise<ReconResponse> => USE_MOCK ? later(M.reconciliation[provider]) : api(`/finance/reconciliation/${provider}/`),
  importStatement: (provider: string, content: string) => USE_MOCK ? later({ ok: true }) : api(`/finance/reconciliation/${provider}/import/`, { method: "POST", json: { content } }),
  archive: (provider: string) => USE_MOCK ? later({ archived: 0 }) : api<{ archived: number }>(`/finance/reconciliation/${provider}/archive/`, { method: "POST" }),
  payables: async (): Promise<Payable[]> => USE_MOCK ? later(M.payables) : (await api<{ results: Payable[] }>("/finance/payouts/payables/")).results,
  expenses: (): Promise<ExpensesResponse> => USE_MOCK ? later(M.expenses) : api("/finance/expenses/"),
  expenseCategories: (): Promise<ExpenseCategoriesResponse> => USE_MOCK ? later(M.expense_categories) : api("/finance/expenses/categories/"),
  addExpense: (v: Record<string, unknown>) => USE_MOCK ? later({ ok: true }) : api("/finance/expenses/", { method: "POST", json: v }),
  approvals: async (status: "pending" | "decided" = "pending"): Promise<ApprovalRow[]> => {
    if (!USE_MOCK) return (await api<{ results: ApprovalRow[] }>(`/finance/approvals/?status=${status}`)).results;
    return later([] as ApprovalRow[]);   // mock: empty until we add demo rows
  },
  decideApproval: (id: string, decision: "approved" | "rejected" | "returned", note = "") =>
    api<ApprovalRow>(`/finance/approvals/${id}/decide/`, { method: "POST", json: { decision, note } }),
  exportOrdersUrl: "/api/v1/finance/reports/orders.csv",

};

