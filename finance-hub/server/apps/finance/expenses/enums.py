from apps.platform.core.enums import StrEnum


class ExpenseStatus(StrEnum):
    WAITING_APPROVAL = "WAITING_APPROVAL"
    APPROVED = "APPROVED"
    VOIDED = "VOIDED"


class CostType(StrEnum):
    FIXED = "FIXED"          # same every period: rent, subscriptions
    VARIABLE = "VARIABLE"    # changes with use: electricity, water, ads
    ONE_OFF = "ONE_OFF"      # a single project or purchase


class Department(StrEnum):
    MANAGEMENT = "MANAGEMENT"
    FINANCE = "FINANCE"
    HR = "HR"
    SALES = "SALES"
    MARKETING = "MARKETING"
    TECH = "TECH"
    CUSTOMER_CARE = "CUSTOMER_CARE"
    MERCHANT_SUPPORT = "MERCHANT_SUPPORT"
    OPERATIONS = "OPERATIONS"
