from django.conf import settings
from django.db import models

from apps.platform.core.enums import as_choices
from apps.platform.core.models import AppendOnlyModel, BaseModel, EncryptedTextField, MoneyField

from .domain import OrderFinancials
from .enums import DeliveryReconStatus, DeliveryStatus, PayoutStatus, TngStatus


class OrderSnapshot(AppendOnlyModel):
    """
    The money facts of an order, frozen when it was recorded (with the rates used then).
    Rates can change later without rewriting history. Never edited: statuses live in OrderLifecycle.
    """

    order_ref = models.CharField(max_length=40, unique=True)          # e.g. MAK-2026-1001
    external_order_id = models.CharField(max_length=60, blank=True)   # id in the consumer app
    ordered_at = models.DateTimeField(db_index=True)
    partner = models.ForeignKey("partners.Partner", on_delete=models.PROTECT, related_name="orders")
    customer_name = EncryptedTextField()    # personal data: encrypted once FernetCipher is on. No phone number kept here.

    food_subtotal = MoneyField()
    platform_fee = MoneyField()
    customer_delivery_fee = MoneyField()
    total_amount = MoneyField()
    commission_rate = models.DecimalField(max_digits=5, decimal_places=4)
    commission_amount = MoneyField()
    partner_share = MoneyField()
    mdr_rate = models.DecimalField(max_digits=5, decimal_places=4)
    estimated_mdr = MoneyField()
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["-ordered_at"]

    def __str__(self):
        return self.order_ref

    def financials(self) -> OrderFinancials:
        life = self.lifecycle
        return OrderFinancials(
            total_amount=self.total_amount, food_subtotal=self.food_subtotal, platform_fee=self.platform_fee,
            customer_delivery_fee=self.customer_delivery_fee, commission_amount=self.commission_amount,
            partner_share=self.partner_share,
            mdr_amount=life.tng_mdr_actual if life.tng_mdr_actual is not None else self.estimated_mdr,
            lalamove_cost=life.lalamove_cost,
        )


class OrderLifecycle(BaseModel):
    """What happens to an order after it is recorded: settlement, delivery cost, payout. This part changes."""

    order = models.OneToOneField(OrderSnapshot, on_delete=models.PROTECT, related_name="lifecycle")
    tng_status = models.CharField(max_length=20, choices=as_choices(TngStatus), default=TngStatus.PENDING_SETTLEMENT.value)
    tng_transaction_id = models.CharField(max_length=60, blank=True)
    tng_mdr_actual = MoneyField(null=True, blank=True)
    delivery_status = models.CharField(max_length=12, choices=as_choices(DeliveryStatus), default=DeliveryStatus.DISPATCHED.value)
    delivery_ref = models.CharField(max_length=60, blank=True)
    lalamove_cost = MoneyField(null=True, blank=True)
    delivery_recon_status = models.CharField(max_length=20, choices=as_choices(DeliveryReconStatus), default=DeliveryReconStatus.UNRECONCILED.value)
    payout_status = models.CharField(max_length=8, choices=as_choices(PayoutStatus), default=PayoutStatus.UNPAID.value, db_index=True)
