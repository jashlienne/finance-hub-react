export type Money = string;
export type WaterfallGroup = { id: string; title: string; profit_only: boolean; rows: { label: string; value: Money }[]; total: { label: string; value: Money } };
export type SummaryResponse = { totals: Record<string, Money | number>; waterfall: WaterfallGroup[] };
export type OrderRow = {
  order_ref: string; ordered_at: string; partner_name: string; customer_name: string; food_subtotal: Money; platform_fee: Money;
  customer_delivery_fee: Money; total_amount: Money; partner_share: Money; lalamove_cost: Money | null; mdr_amount: Money;
  tng_status: string; delivery_status: string; payout_status: string;
  commission_amount?: Money; delivery_margin?: Money; platform_net?: Money;   // absent when the viewer may not see profit
};
export type ReconRow = {
  id: string; external_id: string; order_ref: string; occurred_on: string; amount: Money; fee: Money | null; base_amount: Money;
  surcharge: Money; expected_amount: Money | null; variance: Money | null; delivery_margin: Money | null; status: string; archived: boolean;
};
export type ReconResponse = { provider: string; label: string; results: ReconRow[]; sample_csv?: string; by_status?: Record<string, number>; summary?: { by_status: Record<string, number> } };
export type Payable = { partner_id: string; partner_name: string; order_count: number; amount: Money; can_pay: boolean; hold_reason: string };
export type ExpenseRow = { id: string; expense_date: string; category: string; subcategory: string; title: string; amount: Money; is_recurring: boolean; cost_type: string; vendor: string; department: string; service_start: string | null; service_end: string | null; invoice_number: string; tax_amount: Money; payment_method: string; status: string };
export type ExpenseCategoryNode = { code: string; name: string; is_active: boolean; children: { code: string; name: string; is_active: boolean }[] };
export type ExpenseCategoriesResponse = { results: ExpenseCategoryNode[] };
export type ExpensesResponse = { results: ExpenseRow[]; summary: { total: Money; recurring_total: Money; by_category: { category: string; total: Money }[]; by_subcategory: { category: string; subcategory: string; total: Money }[]; by_cost_type: { cost_type: string; total: Money }[] } };
export type Partner = { id: string; display_name: string };
export type Preview = { total_amount: Money; commission_amount: Money; partner_share: Money; mdr_amount: Money; delivery_margin: Money; platform_net: Money };

export type ApprovalRow = {
  id: string;
  kind: string;          // expense | payout_batch | refund | ...
  amount: string;
  note: string;
  status: string;        // pending | approved | rejected | returned
  target_type: string;
  target_id: string;
  requested_by: string;
  requested_at: string;
  decided_by: string;
  decided_at: string | null;
  decision_note: string;
};