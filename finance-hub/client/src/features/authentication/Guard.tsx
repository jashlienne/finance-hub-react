import { EmptyState } from "@/components/ui/ui";
import { useSession } from "@/context/SessionProvider";

/** Hides a page the viewer may not open. The server enforces the same rule; this only avoids a blank screen. */
export function Guard({ capability, children }: { capability: string; children: React.ReactNode }) {
  const s = useSession();
  if (!s.ready) return <p className="text-sm text-slate-400">Loading…</p>;
  if (!s.can(capability)) return <EmptyState title="You don't have access to this page" hint="Ask the boss if you need it." />;
  return <>{children}</>;
}
