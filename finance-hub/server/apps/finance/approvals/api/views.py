from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.finance.approvals.enums import ApprovalStatus
from apps.finance.approvals.models import ApprovalRequest
from apps.finance.approvals.services import ApprovalService
from apps.finance.hub.access import Capability
from apps.platform.core.api.permissions import require_capability
from apps.platform.core.enums import Module
from apps.platform.core.exceptions import NotFoundError

FINANCE = Module.FINANCE


def approval_row(r) -> dict:
    return {
        "id": str(r.pk), "kind": r.kind, "amount": str(r.amount), "note": r.note, "status": r.status,
        "target_type": r.target_type, "target_id": str(r.target_id),
        "requested_by": r.requested_by.email, "requested_at": r.created_at.isoformat(),
        "decided_by": r.decided_by.email if r.decided_by_id else "",
        "decided_at": r.decided_at.isoformat() if r.decided_at else None, "decision_note": r.decision_note,
    }


class DecisionInput(serializers.Serializer):
    decision = serializers.ChoiceField(choices=[ApprovalStatus.APPROVED.value, ApprovalStatus.REJECTED.value, ApprovalStatus.RETURNED.value])
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, default="")

    def validate(self, attrs):
        if attrs["decision"] != ApprovalStatus.APPROVED.value and not attrs["note"].strip():
            raise serializers.ValidationError({"note": "Say why when you reject or return something."})
        return attrs


class ApprovalListView(APIView):
    permission_classes = [require_capability(Capability.APPROVE, FINANCE)]

    def get(self, request):
        qs = ApprovalRequest.objects.select_related("requested_by", "decided_by")
        if request.query_params.get("status", "pending") == "pending":
            qs = qs.filter(status=ApprovalStatus.PENDING.value).order_by("created_at")
        else:
            qs = qs.exclude(status=ApprovalStatus.PENDING.value).order_by("-decided_at")
        return Response({"results": [approval_row(r) for r in qs[:200]]})


class ApprovalDecideView(APIView):
    permission_classes = [require_capability(Capability.APPROVE, FINANCE)]

    def post(self, request, approval_id):
        data = DecisionInput(data=request.data)
        data.is_valid(raise_exception=True)
        if not ApprovalRequest.objects.filter(pk=approval_id).exists():
            raise NotFoundError("Approval not found.")
        req = ApprovalService(request.user).decide(approval_id, **data.validated_data)
        return Response(approval_row(req))