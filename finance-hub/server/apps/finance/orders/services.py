from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.finance.hub.access import Capability
from apps.finance.hub.base import FinanceService
from apps.finance.partners.models import Partner
from apps.platform.core.exceptions import NotFoundError

from .domain import OrderInput, RateCard, compute_economics, to_financials
from .models import OrderLifecycle, OrderSnapshot
from .repositories import OrderRepository


def rate_card_from_settings() -> RateCard:
    """Scaffold default. Move to a boss-only settings table when the Settings page is built."""
    return RateCard(Decimal(str(settings.FINANCE_COMMISSION_RATE)), Decimal(str(settings.FINANCE_MDR_RATE)))


class OrderService(FinanceService):
    def __init__(self, actor, policy=None, rates=None, orders=None):
        super().__init__(actor, policy)
        self._rates = rates or rate_card_from_settings()
        self._orders = orders or OrderRepository()

    def preview(self, *, food_subtotal, platform_fee, customer_delivery_fee, lalamove_cost=None):
        """What the 'Record order' form shows before saving. The server does the maths, never the browser."""
        self._require(Capability.RECORD_ORDER)
        order = OrderInput(food_subtotal, platform_fee, customer_delivery_fee)
        return to_financials(order, compute_economics(order, self._rates), lalamove_cost)

    def record_order(self, *, partner_id, customer_name, food_subtotal, platform_fee, customer_delivery_fee,
                     ordered_at=None, external_order_id="", order_ref=None):
        self._require(Capability.RECORD_ORDER)
        try:
            partner = Partner.objects.get(pk=partner_id, is_active=True)
        except Partner.DoesNotExist as exc:
            raise NotFoundError("Partner not found.") from exc

        ordered_at = ordered_at or timezone.now()
        order = OrderInput(food_subtotal, platform_fee, customer_delivery_fee)
        econ = compute_economics(order, self._rates)
        with transaction.atomic():
            snapshot = OrderSnapshot.objects.create(
                order_ref=order_ref or self._orders.next_ref(ordered_at.year), external_order_id=external_order_id,
                ordered_at=ordered_at, partner=partner, customer_name=customer_name,
                food_subtotal=food_subtotal, platform_fee=platform_fee, customer_delivery_fee=customer_delivery_fee,
                total_amount=econ.total_amount, commission_rate=self._rates.commission_rate,
                commission_amount=econ.commission_amount, partner_share=econ.partner_share,
                mdr_rate=self._rates.mdr_rate, estimated_mdr=econ.estimated_mdr, recorded_by=self._actor,
            )
            OrderLifecycle.objects.create(order=snapshot)
            self._audit("order.recorded", target=snapshot, metadata={"order_ref": snapshot.order_ref})
        return snapshot
