from apps.platform.core.enums import StrEnum


class BatchStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    RELEASED = "released"
    REJECTED = "rejected"
    FAILED = "failed"


class LineStatus(StrEnum):
    READY = "ready"
    HELD = "held"
    PAID = "paid"
    FAILED = "failed"
