from apps.platform.core.enums import StrEnum


class RefundStatus(StrEnum):
    DRAFT = "draft"
    WAITING_APPROVAL = "waiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"
