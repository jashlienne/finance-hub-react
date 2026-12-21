from decimal import Decimal

from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.finance.hub.access import Capability
from apps.finance.orders.presenters import hide_profit, order_row
from apps.finance.orders.repositories import OrderRepository
from apps.finance.orders.services import OrderService
from apps.platform.core.api.permissions import require_capability
from apps.platform.core.enums import Module
from apps.platform.core.policies import policy_for

FINANCE = Module.FINANCE


def meta_of(order) -> dict:
    life = order.lifecycle
    return {
        "order_ref": order.order_ref, "ordered_at": order.ordered_at.isoformat(), "partner_id": str(order.partner_id),
        "partner_name": order.partner.display_name, "customer_name": order.customer_name,
        "tng_status": life.tng_status, "tng_transaction_id": life.tng_transaction_id,
        "delivery_status": life.delivery_status, "delivery_ref": life.delivery_ref, "payout_status": life.payout_status,
    }


class OrderInputSerializer(serializers.Serializer):
    partner_id = serializers.UUIDField(required=False)
    customer_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    food_subtotal = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0.01"))
    platform_fee = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0"))
    customer_delivery_fee = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0"))
    lalamove_cost = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0"), required=False, allow_null=True)


class OrderListView(APIView):
    permission_classes = [require_capability(Capability.VIEW_TRANSACTIONS, FINANCE)]

    def get(self, request):
        can_profit = policy_for(request.user, FINANCE).can(Capability.VIEW_PROFIT_AND_CASH)
        qs = OrderRepository().with_lifecycle()
        q = request.query_params.get("q", "").strip()
        if q:
            qs = qs.filter(order_ref__icontains=q) | qs.filter(partner__display_name__icontains=q)
        rows = [order_row(meta_of(o), o.financials()) for o in qs.order_by("-ordered_at")[:500]]
        return Response({"results": rows if can_profit else [hide_profit(r) for r in rows]})


class OrderPreviewView(APIView):
    permission_classes = [require_capability(Capability.RECORD_ORDER, FINANCE)]

    def post(self, request):
        data = OrderInputSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        v = data.validated_data
        fin = OrderService(request.user).preview(
            food_subtotal=v["food_subtotal"], platform_fee=v["platform_fee"],
            customer_delivery_fee=v["customer_delivery_fee"], lalamove_cost=v.get("lalamove_cost"),
        )
        return Response({
            "total_amount": fin.total_amount, "commission_amount": fin.commission_amount, "partner_share": fin.partner_share,
            "mdr_amount": fin.mdr_amount, "delivery_margin": fin.delivery_margin, "platform_net": fin.platform_net,
        })


class OrderCreateView(APIView):
    permission_classes = [require_capability(Capability.RECORD_ORDER, FINANCE)]

    def post(self, request):
        data = OrderInputSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        v = data.validated_data
        order = OrderService(request.user).record_order(
            partner_id=v["partner_id"], customer_name=v.get("customer_name", ""), food_subtotal=v["food_subtotal"],
            platform_fee=v["platform_fee"], customer_delivery_fee=v["customer_delivery_fee"],
        )
        return Response({"order_ref": order.order_ref}, status=201)
