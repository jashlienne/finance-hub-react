from apps.platform.core.enums import StrEnum


class Provider(StrEnum):
    TNG = "tng"
    LALAMOVE = "lalamove"


class ReconStatus(StrEnum):
    # payment provider (TNG)
    MATCHED = "MATCHED"
    AMOUNT_MISMATCH = "AMOUNT_MISMATCH"
    # delivery provider (Lalamove)
    MATCHED_PROFITABLE = "MATCHED_PROFITABLE"
    MATCHED_SUBSIDIZED = "MATCHED_SUBSIDIZED"
    SURCHARGE_ALERT = "SURCHARGE_ALERT"
    # either
    UNMATCHED_IN_DB = "UNMATCHED_IN_DB"
