from apps.platform.core.enums import StrEnum


class AccountType(StrEnum):
    ASSET = "asset"
    LIABILITY = "liability"
    EQUITY = "equity"
    REVENUE = "revenue"
    EXPENSE = "expense"


class EntrySide(StrEnum):
    DEBIT = "debit"
    CREDIT = "credit"


class PeriodStatus(StrEnum):
    OPEN = "open"
    CLOSED = "closed"
