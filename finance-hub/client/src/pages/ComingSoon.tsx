import { useLocation } from "react-router-dom";
import { findNavItem } from "@/components/layout/navigation";
import { Card, EmptyState, PageHeader } from "@/components/ui/ui";

export default function ComingSoon() {
  const item = findNavItem(useLocation().pathname);
  return (
    <>
      <PageHeader title={item?.label ?? "Not found"} subtitle={item?.blurb} />
      <Card><EmptyState title={item ? "Planned, not built yet" : "This page does not exist"} hint={item ? "It is in the scaffold so the navigation and permissions are already in place." : undefined} /></Card>
    </>
  );
}
