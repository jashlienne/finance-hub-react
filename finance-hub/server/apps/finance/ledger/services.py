from django.db import transaction
from django.utils import timezone

from apps.finance.hub.access import Capability
from apps.platform.core.exceptions import NotFoundError, PeriodClosedError
from apps.finance.hub.base import FinanceService

from .domain import LineSpec, reverse_lines, validate_lines
from .enums import PeriodStatus
from .models import JournalEntry, JournalLine
from .repositories import AccountRepository, PeriodRepository


class LedgerService(FinanceService):
    def __init__(self, actor, policy=None, accounts=None, periods=None):
        super().__init__(actor, policy)
        self._accounts = accounts or AccountRepository()
        self._periods = periods or PeriodRepository()

    def post_entry(self, *, reference, entry_date, description, lines, source_type="", source_id=None, reverses=None):
        self._require(Capability.POST_LEDGER_ENTRY)
        validate_lines(lines)

        period = self._periods.get_or_open_for(entry_date)
        if not period.is_open:
            raise PeriodClosedError(f"Period {period.year}-{period.month:02d} is closed.")

        accounts = self._accounts.by_codes(l.account_code for l in lines)
        missing = {l.account_code for l in lines} - set(accounts)
        if missing:
            raise NotFoundError(f"Unknown or inactive accounts: {sorted(missing)}")

        with transaction.atomic():
            entry = JournalEntry.objects.create(
                reference=reference, entry_date=entry_date, description=description, period=period,
                source_type=source_type, source_id=source_id, posted_by=self._actor, reverses=reverses,
            )
            JournalLine.objects.bulk_create([
                JournalLine(entry=entry, account=accounts[l.account_code], side=l.side, amount=l.amount, memo=l.memo)
                for l in lines
            ])
            self._audit("ledger.post_entry", target=entry, metadata={"reference": reference})
        return entry

    def reverse_entry(self, entry, *, reason, entry_date, reference):
        """Adjusting entry. The original row is never touched."""
        self._require(Capability.POST_LEDGER_ENTRY)
        original = [
            LineSpec(l.account.code, l.side, l.amount, l.memo) for l in entry.lines.select_related("account")
        ]
        return self.post_entry(
            reference=reference, entry_date=entry_date, description=f"Reversal of {entry.reference}: {reason}",
            lines=reverse_lines(original), source_type="adjustment", reverses=entry,
        )

    def close_period(self, year, month):
        self._require(Capability.CLOSE_PERIOD)
        with transaction.atomic():
            period = self._periods.get(year=year, month=month)
            period.status = PeriodStatus.CLOSED.value
            period.closed_at = timezone.now()
            period.closed_by = self._actor
            period.save()
            self._audit("ledger.close_period", target=period)
        return period

    def reopen_period(self, year, month, *, reason):
        self._require(Capability.REOPEN_PERIOD)
        with transaction.atomic():
            period = self._periods.get(year=year, month=month)
            period.status = PeriodStatus.OPEN.value
            period.closed_at = None
            period.closed_by = None
            period.save()
            self._audit("ledger.reopen_period", target=period, metadata={"reason": reason})
        return period
