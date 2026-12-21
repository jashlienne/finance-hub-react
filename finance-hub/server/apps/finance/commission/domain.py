"""Pure commission calculation. No Django. Rates and tiers come from the boss-only plan."""
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from apps.platform.core.exceptions import ValidationDomainError

TWO_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class Tier:
    min_attainment_pct: Decimal
    rate_pct: Decimal
    bonus: Decimal = Decimal("0")


def calculate_commission(sales: Decimal, target: Decimal, tiers, clawbacks: Decimal = Decimal("0")):
    """Returns (attainment_pct, commission). Highest tier whose minimum is reached applies."""
    if target <= 0:
        raise ValidationDomainError("Target must be more than zero.")
    attainment = (sales / target * 100).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    eligible = [t for t in tiers if attainment >= t.min_attainment_pct]
    if not eligible:
        return attainment, Decimal("0.00")
    tier = max(eligible, key=lambda t: t.min_attainment_pct)
    gross = sales * tier.rate_pct / 100 + tier.bonus
    commission = max(gross - clawbacks, Decimal("0"))
    return attainment, commission.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
