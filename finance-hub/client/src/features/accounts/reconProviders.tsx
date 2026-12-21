/** Only the DIFFERENCES between providers live here. The workbench itself is written once. */
import { formatMYR } from "@/utils/money";
import type { ReconRow } from "@/types/finance";

export type Col = { key: string; header: string; render: (r: ReconRow) => React.ReactNode; align?: "right" };
export type ProviderView = { title: string; subtitle: string; importLabel: string; archiveLabel: string; headline: string[]; columns: Col[] };

const base: Col[] = [
  { key: "ext", header: "Provider ID", render: (r) => <span className="font-mono text-xs">{r.external_id}</span> },
  { key: "ord", header: "Order", render: (r) => <span className="font-mono text-xs">{r.order_ref}</span> },
];

export const providerViews: Record<string, ProviderView> = {
  tng: {
    title: "TNG settlements", subtitle: "Upload the daily TNG statement to match payments to orders and capture the exact fee.",
    importLabel: "Import TNG statement", archiveLabel: "Archive matched", headline: ["MATCHED", "AMOUNT_MISMATCH", "UNMATCHED_IN_DB"],
    columns: [...base,
      { key: "amt", header: "Statement", align: "right", render: (r) => formatMYR(r.amount) },
      { key: "exp", header: "Order total", align: "right", render: (r) => formatMYR(r.expected_amount) },
      { key: "var", header: "Difference", align: "right", render: (r) => formatMYR(r.variance) },
      { key: "fee", header: "TNG fee", align: "right", render: (r) => formatMYR(r.fee) }],
  },
  lalamove: {
    title: "Delivery (Lalamove)", subtitle: "Upload the Lalamove statement to get real delivery cost per order and flag surcharges.",
    importLabel: "Import Lalamove statement", archiveLabel: "Archive reconciled", headline: ["MATCHED_PROFITABLE", "MATCHED_SUBSIDIZED", "SURCHARGE_ALERT", "UNMATCHED_IN_DB"],
    columns: [...base,
      { key: "base", header: "Base fare", align: "right", render: (r) => formatMYR(r.base_amount) },
      { key: "sur", header: "Surcharge", align: "right", render: (r) => formatMYR(r.surcharge) },
      { key: "tot", header: "Charged", align: "right", render: (r) => formatMYR(r.amount) },
      { key: "mar", header: "Delivery margin", align: "right", render: (r) => formatMYR(r.delivery_margin) }],
  },
};
