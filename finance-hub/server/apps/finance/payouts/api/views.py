from rest_framework.response import Response
from rest_framework.views import APIView

from apps.finance.hub.access import Capability
from apps.finance.payouts.models import PayoutBatch
from apps.finance.payouts.services import PayoutService
from apps.platform.core.api.permissions import require_capability
from apps.platform.core.enums import Module

FINANCE = Module.FINANCE


def batch_row(b) -> dict:
    lines = list(b.lines.all())
    return {"id": str(b.pk), "reference": b.reference, "status": b.status, "period_start": b.period_start,
            "period_end": b.period_end, "line_count": len(lines),
            "total_net": sum((l.net for l in lines), 0), "held_count": sum(1 for l in lines if l.status == "held")}


class PartnerPayablesView(APIView):
    permission_classes = [require_capability(Capability.VIEW_TRANSACTIONS, FINANCE)]

    def get(self, request):
        return Response({"results": PayoutService(request.user).partner_payables()})


class BatchListCreateView(APIView):
    permission_classes = [require_capability(Capability.VIEW_TRANSACTIONS, FINANCE)]

    def get(self, request):
        return Response({"results": [batch_row(b) for b in PayoutBatch.objects.order_by("-created_at")[:100]]})

    def post(self, request):
        # the service checks PREPARE_PAYOUT itself (and audits a blocked attempt)
        return Response(batch_row(PayoutService(request.user).create_batch_from_unpaid()), status=201)


class BatchSubmitView(APIView):
    permission_classes = [require_capability(Capability.PREPARE_PAYOUT, FINANCE)]

    def post(self, request, batch_id):
        batch = PayoutBatch.objects.get(pk=batch_id)
        return Response(batch_row(PayoutService(request.user).submit_for_approval(batch)))


class BatchReleaseView(APIView):
    permission_classes = [require_capability(Capability.RELEASE_PAYOUT, FINANCE)]

    def post(self, request, batch_id):
        batch = PayoutBatch.objects.get(pk=batch_id)
        return Response(batch_row(PayoutService(request.user).release(batch)))
