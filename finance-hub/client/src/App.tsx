import { BrowserRouter, Navigate, Outlet, Route, Routes } from "react-router-dom";
import { ModuleShell } from "@/components/layout/ModuleShell";
import { financeNav } from "@/components/layout/navigation";
import { SessionProvider } from "@/context/SessionProvider";
import { ReconciliationWorkbench } from "@/features/accounts/ReconciliationWorkbench";
import ComingSoon from "@/pages/ComingSoon";
import { Dashboard } from "@/pages/Dashboard/Dashboard";
import { OrdersPage } from "@/pages/Transactions/OrdersPage";
import { ExpensesPage } from "@/pages/Transactions/ExpensesPage";
import { PartnerPayables } from "@/pages/Transactions/PartnerPayables";
import { ApprovalsPage } from "@/pages/Approvals/ApprovalsPage"; 

function Layout() {
  return <SessionProvider><ModuleShell title="Mak Finance Hub" nav={financeNav}><Outlet /></ModuleShell></SessionProvider>;
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/finance" replace />} />
        <Route path="/finance" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="orders" element={<OrdersPage />} />
          <Route path="expenses" element={<ExpensesPage />} />
          <Route path="payouts/partners" element={<PartnerPayables />} />
          <Route path="settlements/tng" element={<ReconciliationWorkbench key="tng" provider="tng" />} />
          <Route path="delivery/lalamove" element={<ReconciliationWorkbench key="lalamove" provider="lalamove" />} />
          <Route path="approvals" element={<ApprovalsPage />} />
          <Route path="*" element={<ComingSoon />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
