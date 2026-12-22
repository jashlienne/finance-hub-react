import { useState } from "react";
import { Guard } from "@/features/authentication/Guard";
import { Button, Card, DataTable, PageHeader } from "@/components/ui/ui";
import { formatMYR } from "@/utils/money";
import { financeApi } from "@/services/financeApi";
import { useAsync } from "@/hooks/useAsync";
import type { ApprovalRow } from "@/types/finance";

export function ApprovalsPage() {
  return <Guard capability="approve"><Body /></Guard>;
}

function Body() {
  const [refresh, setRefresh] = useState(0);
  const { data, loading } = useAsync(() => financeApi.approvals("pending"), [refresh]);
  // which row is asking for a reason (Reject or Return), and what was typed
  const [open, setOpen] = useState<{ id: string; decision: "rejected" | "returned" } | null>(null);
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function decide(id: string, decision: "approved" | "rejected" | "returned", text = "") {
    setBusy(true);
    setError("");
    try {
      await financeApi.decideApproval(id, decision, text);
      setOpen(null);
      setNote("");
      setRefresh((n) => n + 1);   // reload the pending list
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setBusy(false);
    }
  }

  const cols = [
    { key: "k", header: "Type", render: (r: ApprovalRow) => <b>{r.kind}</b> },
    { key: "a", header: "Amount", align: "right" as const, render: (r: ApprovalRow) => formatMYR(r.amount) },
    { key: "n", header: "What", render: (r: ApprovalRow) => r.note || "—" },
    { key: "by", header: "Requested by", render: (r: ApprovalRow) => r.requested_by },
    { key: "at", header: "When", render: (r: ApprovalRow) => new Date(r.requested_at).toLocaleString("en-MY") },
    {
      key: "act",
      header: "Decide",
      render: (r: ApprovalRow) =>
        open && open.id === r.id ? (
          <div className="flex min-w-[260px] flex-col gap-2">
            <textarea
              value={note}
              onChange={(e) => setNote(e.target.value)}
              placeholder="Why? (required)"
              rows={2}
              className="rounded-lg border border-slate-200 p-2 text-xs"
            />
            <div className="flex gap-2">
              <Button variant="danger" disabled={busy || !note.trim()} onClick={() => decide(r.id, open.decision, note.trim())}>
                Confirm {open.decision}
              </Button>
              <Button onClick={() => { setOpen(null); setNote(""); }}>Cancel</Button>
            </div>
          </div>
        ) : (
          <div className="flex gap-2">
            <Button variant="primary" disabled={busy} onClick={() => decide(r.id, "approved")}>Approve</Button>
            <Button disabled={busy} onClick={() => setOpen({ id: r.id, decision: "rejected" })}>Reject</Button>
            <Button disabled={busy} onClick={() => setOpen({ id: r.id, decision: "returned" })}>Return</Button>
          </div>
        ),
    },
  ];

  return (
    <>
      <PageHeader title="Approvals" subtitle="Waiting for your decision. Reject or return needs a reason." />
      {error && <p className="mb-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      <Card>
        {loading && !data ? (
          <p className="p-6 text-sm text-slate-400">Loading…</p>
        ) : (
          <DataTable columns={cols} rows={data ?? []} rowKey={(r) => r.id} empty="Nothing waiting for you" />
        )}
      </Card>
    </>
  );
}