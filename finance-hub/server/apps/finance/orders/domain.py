"""
Order economics: the ONE place the money split is calculated. Pure Python, no Django.

  customer pays   = food + platform fee + delivery fee
  commission      = food x commission rate           (Mak-Online's cut of the food)
  partner share   = food - commission                (what the chef / merchant is owed)
  TNG MDR         = customer total x MDR rate        (payment gateway fee)
  delivery margin = delivery fee - actual Lalamove cost
  platform net    = commission + platform fee + delivery margin - MDR
"""
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Optional

from apps.platform.core.exceptions import ValidationDomainError

TWO_PLACES = Decimal("0.01")


def money(value) -> Decimal:
    return Decimal(str(value)).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class RateCard:
    commission_rate: Decimal      # 0.10 = 10%
    mdr_rate: Decimal             # 0.012 = 1.2%

    def __post_init__(self):
        for name in ("commission_rate", "mdr_rate"):
            value = getattr(self, name)
            if not (Decimal("0") <= value < Decimal("1")):
                raise ValidationDomainError(f"{name} must be between 0 and 1.")


@dataclass(frozen=True)
class OrderInput:
    food_subtotal: Decimal
    platform_fee: Decimal
    customer_delivery_fee: Decimal


@dataclass(frozen=True)
class OrderEconomics:
    total_amount: Decimal
    commission_amount: Decimal
    partner_share: Decimal
    estimated_mdr: Decimal


@dataclass(frozen=True)
class OrderFinancials:
    """Facts about one order as the P&L sees it (estimated or actual MDR, known or unknown delivery cost)."""

    total_amount: Decimal
    food_subtotal: Decimal
    platform_fee: Decimal
    customer_delivery_fee: Decimal
    commission_amount: Decimal
    partner_share: Decimal
    mdr_amount: Decimal
    lalamove_cost: Optional[Decimal] = None

    @property
    def delivery_margin(self) -> Decimal:
        if self.lalamove_cost is None:
            return Decimal("0.00")
        return money(self.customer_delivery_fee - self.lalamove_cost)

    @property
    def platform_net(self) -> Decimal:
        return money(self.commission_amount + self.platform_fee + self.delivery_margin - self.mdr_amount)


def compute_economics(order: OrderInput, rates: RateCard) -> OrderEconomics:
    for name in ("food_subtotal", "platform_fee", "customer_delivery_fee"):
        value = getattr(order, name)
        if not isinstance(value, Decimal):
            raise ValidationDomainError("Amounts must be Decimal, never float.")
        if value < 0:
            raise ValidationDomainError(f"{name} cannot be negative.")
    if order.food_subtotal <= 0:
        raise ValidationDomainError("Food subtotal must be more than zero.")
    total = money(order.food_subtotal + order.platform_fee + order.customer_delivery_fee)
    commission = money(order.food_subtotal * rates.commission_rate)
    return OrderEconomics(
        total_amount=total,
        commission_amount=commission,
        partner_share=money(order.food_subtotal - commission),
        estimated_mdr=money(total * rates.mdr_rate),
    )


def to_financials(order: OrderInput, econ: OrderEconomics, lalamove_cost: Optional[Decimal] = None) -> OrderFinancials:
    return OrderFinancials(
        total_amount=econ.total_amount, food_subtotal=order.food_subtotal, platform_fee=order.platform_fee,
        customer_delivery_fee=order.customer_delivery_fee, commission_amount=econ.commission_amount,
        partner_share=econ.partner_share, mdr_amount=econ.estimated_mdr, lalamove_cost=lalamove_cost,
    )
