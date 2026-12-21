import { useState } from "react";
import { Guard } from "@/features/authentication/Guard";
import { useSession } from "@/context/SessionProvider";
import { Button, Card, DataTable, Modal, PageHeader, StatTile, StatusBadge, Toast } from "@/components/ui/ui";
import { humanize } from "@/utils/money";
import { financeApi } from "@/services/financeApi";
import { useAsync } from "@/hooks/useAsync";
import { providerViews } from "@/features/accounts/reconProviders";
import type { ReconRow } from "@/types/finance";

export function ReconciliationWorkbench({ provider }: { provider: string }) {
  return <Guard capability="reconcile"><Body provider={provider} /></Guard>;
}

function Body({ provider }: { provider: string }) {
  const s = useSession();
  const v = providerViews[provider];
  const { data, loading, reload } = useAsync(() => financeApi.recon(provider), [provider]);
  const [importing, setImporting] = useState(false);
  const [text, setText] = useState("");
  const [err, setErr] = useState("");
  const [toast, setToast] = useState("");
  const flash = (m: string) => { setToast(m); setTimeout(() => setToast(""), 3000); };

  const counts: Record<string, number> = data?.by_status ?? data?.summary?.by_status ?? Object.fromEntries(
    (data?.results ?? []).reduce((m, r) => m.set(r.status, (m.get(r.status) ?? 0) + 1), new Map<string, number>()));

  const doImport = async () => {
    setErr("");
    try { await financeApi.importStatement(provider, text); setImporting(false); setText(""); reload(); flash("Statement imported"); }
    catch (e: any) { setErr(e.message); }
  };
  const doArchive = async () => {
    if (!confirm("Hide reconciled rows from the active list? Nothing is deleted.")) return;
    const r = await financeApi.archive(provider); reload(); flash(`${r.archived} rows archived`);
  };
  const cols = [...v.columns, { key: "st", header: "Status", render: (r: ReconRow) => <StatusBadge status={r.status} /> }];

  return (
    <>
      <PageHeader title={v.title} subtitle={v.subtitle} actions={<>
        {s.can("archive_reconciled") && <Button onClick={doArchive}>🗄 {v.archiveLabel}</Button>}
        {s.can("import_statement") && <Button variant="primary" onClick={() => { setText(data?.sample_csv ?? ""); setImporting(true); }}>⬆ {v.importLabel}</Button>}
      </>} />
      <div className="mb-5 grid grid-cols-2 gap-3 lg:grid-cols-4">
        {v.headline.map((k) => <StatTile key={k} label={humanize(k)} value={String(counts[k] ?? 0)} tone={k.includes("MISMATCH") || k.includes("ALERT") || k.includes("UNMATCHED") ? ((counts[k] ?? 0) > 0 ? "bad" : undefined) : undefined} />)}
      </div>
      <Card>{loading && !data ? <p className="p-6 text-sm text-slate-400">Loading…</p> : <DataTable columns={cols} rows={data?.results ?? []} rowKey={(r) => r.id} empty="No statement imported yet" />}</Card>
      {importing && (
        <Modal title={v.importLabel} onClose={() => setImporting(false)}>
          <p className="mb-2 text-xs text-slate-500">Paste the CSV. The same file cannot be imported twice.</p>
          <textarea value={text} onChange={(e) => setText(e.target.value)} rows={8} className="w-full rounded-xl border border-slate-200 p-3 font-mono text-xs" />
          {err && <p className="mt-2 text-sm text-red-600">{err}</p>}
          <div className="mt-3 flex justify-end gap-2"><Button onClick={() => setImporting(false)}>Cancel</Button><Button variant="primary" onClick={doImport} disabled={!text.trim()}>Import</Button></div>
        </Modal>
      )}
      {toast && <Toast message={toast} />}
    </>
  );
}
