from apps.platform.core.enums import StrEnum


class StatementStatus(StrEnum):
    DRAFT = "draft"
    MANAGER_REVIEWED = "manager_reviewed"
    APPROVED = "approved"
    PAID = "paid"
