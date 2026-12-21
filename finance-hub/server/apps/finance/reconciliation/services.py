import hashlib

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.finance.hub.access import Capability
from apps.finance.hub.base import FinanceService
from apps.finance.orders.models import OrderSnapshot
from apps.platform.core.exceptions import InvalidStateError, ValidationDomainError

from .domain import OrderView, ReconciliationEngine, summarize_results
from .models import StatementEntry, StatementImport
from .providers import get_kit


class ReconciliationService(FinanceService):
    """The same service for every provider. The provider only chooses the parser and the rule."""

    def import_statement(self, provider, text, file_name=""):
        self._require(Capability.IMPORT_STATEMENT)
        kit = get_kit(provider)
        digest = hashlib.sha256((text or "").encode("utf-8")).hexdigest()
        if StatementImport.objects.filter(provider=kit.provider.value, file_sha256=digest).exists():
            raise InvalidStateError("This statement file was already imported.")

        lines = kit.parser.parse(text)
        if not lines:
            raise ValidationDomainError("The statement has no rows.")

        snaps = {o.order_ref: o for o in OrderSnapshot.objects.filter(order_ref__in={l.order_ref for l in lines})
                 .select_related("lifecycle")}
        views = [OrderView(o.order_ref, o.total_amount, o.customer_delivery_fee) for o in snaps.values()]
        results = ReconciliationEngine(kit.rule).run(views, lines)

        try:
            with transaction.atomic():
                imp = StatementImport.objects.create(
                    provider=kit.provider.value, file_name=file_name, file_sha256=digest,
                    row_count=len(lines), imported_by=self._actor,
                )
                entries = []
                for r in results:
                    snap = snaps.get(r.line.order_ref) if r.matched else None
                    entries.append(StatementEntry(
                        statement=imp, provider=kit.provider.value, external_id=r.line.external_id,
                        order_ref=r.line.order_ref, order=snap, occurred_on=r.line.occurred_on, amount=r.line.amount,
                        fee=r.line.fee, base_amount=r.line.base, surcharge=r.line.surcharge,
                        expected_amount=r.expected_amount, variance=r.variance, delivery_margin=r.delivery_margin,
                        status=r.status.value, strategy=r.strategy, confidence=r.confidence, details=r.line.details,
                    ))
                    updates = kit.rule.lifecycle_updates(r) if snap else {}
                    if updates:
                        life = snap.lifecycle
                        for name, value in updates.items():
                            setattr(life, name, value)
                        life.save()
                StatementEntry.objects.bulk_create(entries)
                summary = summarize_results(results)
                self._audit("statement.import", target=imp, metadata={"provider": kit.provider.value, "rows": len(lines),
                                                                      "by_status": summary["by_status"]})
        except IntegrityError as exc:       # two people uploading the same file at the same moment
            raise InvalidStateError("This statement file was already imported.") from exc
        return imp, results

    def workbench(self, provider, include_archived=False):
        self._require(Capability.RECONCILE)
        kit = get_kit(provider)
        qs = StatementEntry.objects.filter(provider=kit.provider.value)
        if not include_archived:
            qs = qs.filter(archived_at__isnull=True)
        return kit, list(qs.order_by("created_at", "external_id")[:2000])

    def archive_reconciled(self, provider):
        """Replaces the prototype's 'purge'. Rows are hidden from the active queue, never deleted."""
        self._require(Capability.ARCHIVE_RECONCILED)
        kit = get_kit(provider)
        with transaction.atomic():
            count = StatementEntry.objects.filter(
                provider=kit.provider.value, archived_at__isnull=True,
                status__in=[s.value for s in kit.rule.archivable],
            ).update(archived_at=timezone.now())
            self._audit("statement.archive_reconciled", metadata={"provider": kit.provider.value, "rows": count})
        return count
