from apps.platform.core.enums import StrEnum


class ApprovalKind(StrEnum):
    REFUND = "refund"
    PAYOUT_BATCH = "payout_batch"
    ADJUSTMENT = "adjustment"
    COMMISSION_RUN = "commission_run"
    WRITE_OFF = "write_off"
    BANK_CHANGE = "bank_change"
    EXPENSE = "expense"


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    RETURNED = "returned"
