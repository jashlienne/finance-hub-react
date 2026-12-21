import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api } from "@/services/client";
import roles from "@/context/roles.generated.json";

export const USE_MOCK = import.meta.env.VITE_USE_MOCK === "1";
export type FinanceRole = keyof typeof roles.finance;

type Session = {
  ready: boolean; email: string; role: string | null;
  can: (capability?: string) => boolean;
  mockRole: FinanceRole; setMockRole: (r: FinanceRole) => void;
};
const Ctx = createContext<Session | null>(null);

export function SessionProvider({ children }: { children: React.ReactNode }) {
  const [mockRole, setMockRole] = useState<FinanceRole>("superadmin");
  const [real, setReal] = useState<{ email: string; role: string; caps: string[] } | null>(null);
  const [ready, setReady] = useState(USE_MOCK);

  useEffect(() => {
    if (USE_MOCK) return;
    api<{ email: string; modules: Record<string, { role: string; capabilities: string[] }> }>("/auth/me/")
      .then((me) => { const m = me.modules.finance; if (m) setReal({ email: me.email, role: m.role, caps: m.capabilities }); })
      .catch(() => setReal(null)).finally(() => setReady(true));
  }, []);

  const caps = useMemo(() => new Set(USE_MOCK ? roles.finance[mockRole] : real?.caps ?? []), [mockRole, real]);
  const can = useCallback((c?: string) => !c || caps.has(c), [caps]);
  const value: Session = { ready, email: USE_MOCK ? "demo@mak-online.com" : real?.email ?? "", role: USE_MOCK ? mockRole : real?.role ?? null, can, mockRole, setMockRole };
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useSession() {
  const v = useContext(Ctx);
  if (!v) throw new Error("useSession must be used inside SessionProvider");
  return v;
}
