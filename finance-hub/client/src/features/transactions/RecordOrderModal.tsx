import { useEffect, useState } from "react";
import { Button, Modal } from "@/components/ui/ui";
import { formatMYR } from "@/utils/money";
import { financeApi } from "@/services/financeApi";
import type { Partner, Preview } from "@/types/finance";

export function RecordOrderModal({ onClose, onSaved }: { onClose: () => void; onSaved: () => void }) {
  const [partners, setPartners] = useState<Partner[]>([]);
  const [f, setF] = useState({ partner_id: "", customer_name: "", food_subtotal: "", platform_fee: "1.50", customer_delivery_fee: "" });
  const [preview, setPreview] = useState<Preview | null>(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => { financeApi.partners().then(setPartners); }, []);
  useEffect(() => {   // the server does the maths; we only show its answer
    if (!Number(f.food_subtotal)) { setPreview(null); return; }
    const t = setTimeout(() => financeApi.preview(f).then(setPreview).catch(() => setPreview(null)), 300);
    return () => clearTimeout(t);
  }, [f.food_subtotal, f.platform_fee, f.customer_delivery_fee]);  // eslint-disable-line react-hooks/exhaustive-deps

  const set = (k: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setF({ ...f, [k]: e.target.value });
  const save = async () => {
    setBusy(true); setErr("");
    try { await financeApi.recordOrder(f); onSaved(); onClose(); } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };
  const input = "w-full rounded-xl border border-slate-200 px-3 py-2 text-sm";
  return (
    <Modal title="Record order" onClose={onClose}>
      <div className="space-y-3">
        <select className={input} value={f.partner_id} onChange={set("partner_id")}><option value="">Choose partner…</option>{partners.map((p) => <option key={p.id} value={p.id}>{p.display_name}</option>)}</select>
        <input className={input} placeholder="Customer name" value={f.customer_name} onChange={set("customer_name")} />
        <div className="grid grid-cols-3 gap-2">
          <input className={input} inputMode="decimal" placeholder="Food" value={f.food_subtotal} onChange={set("food_subtotal")} />
          <input className={input} inputMode="decimal" placeholder="Platform fee" value={f.platform_fee} onChange={set("platform_fee")} />
          <input className={input} inputMode="decimal" placeholder="Delivery fee" value={f.customer_delivery_fee} onChange={set("customer_delivery_fee")} />
        </div>
        {preview && (
          <div className="rounded-xl bg-slate-50 p-3 text-xs">
            <div className="flex justify-between"><span>Customer pays</span><b className="font-mono">{formatMYR(preview.total_amount)}</b></div>
            <div className="flex justify-between"><span>Partner receives</span><b className="font-mono">{formatMYR(preview.partner_share)}</b></div>
          </div>
        )}
        {err && <p className="text-sm text-red-600">{err}</p>}
        <div className="flex justify-end gap-2"><Button onClick={onClose}>Cancel</Button><Button variant="primary" disabled={busy || !f.partner_id || !preview} onClick={save}>Save order</Button></div>
      </div>
    </Modal>
  );
}
