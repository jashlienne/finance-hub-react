"""Pure Python (no Django import) so rules can be tested without a database."""
from enum import Enum


class StrEnum(str, Enum):
    def __str__(self):
        return self.value


def as_choices(enum_cls):
    """Turn an Enum into Django `choices`."""
    return [(m.value, m.name.replace("_", " ").title()) for m in enum_cls]


class Module(StrEnum):
    """Independent modules of the Mak-Online internal hub."""
    CRM = "crm"
    ITSM = "itsm"
    FINANCE = "finance"


class Role(StrEnum):
    """Roles are shared. What each role may DO is defined per module (see register_module_capabilities)."""
    SUPERADMIN = "superadmin"          # the boss
    FINANCE_STAFF = "finance_staff"
    SALES_MANAGER = "sales_manager"
    SALES_REP = "sales_rep"
    PARTNER = "partner"                # merchant / chef or rider
    AUDITOR = "auditor"
    IT_ADMIN = "it_admin"              # technical only, no financial data
    SYSTEM = "system"                  # service account for automated posting
