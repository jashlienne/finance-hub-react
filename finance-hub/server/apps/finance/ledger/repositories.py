from apps.platform.core.repositories import BaseRepository

from .enums import PeriodStatus
from .models import Account, JournalEntry, Period


class AccountRepository(BaseRepository):
    model = Account

    def by_codes(self, codes):
        found = {a.code: a for a in self.model.objects.filter(code__in=set(codes), is_active=True)}
        return found


class PeriodRepository(BaseRepository):
    model = Period

    def get_or_open_for(self, on_date):
        period, _ = self.model.objects.get_or_create(
            year=on_date.year, month=on_date.month, defaults={"status": PeriodStatus.OPEN.value}
        )
        return period


class JournalEntryRepository(BaseRepository):
    model = JournalEntry
