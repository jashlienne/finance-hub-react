from datetime import date

from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.finance.hub.access import Capability
from apps.finance.reports.services import ReportService
from apps.platform.core.api.permissions import require_capability
from apps.platform.core.enums import Module
from apps.platform.core.exceptions import ValidationDomainError

FINANCE = Module.FINANCE


def _dates(request):
    try:
        start = date.fromisoformat(request.query_params["date_from"]) if request.query_params.get("date_from") else None
        end = date.fromisoformat(request.query_params["date_to"]) if request.query_params.get("date_to") else None
    except ValueError as exc:
        raise ValidationDomainError("Dates must look like 2026-10-31.") from exc
    return start, end


class SummaryView(APIView):
    permission_classes = [require_capability(Capability.VIEW_DASHBOARD, FINANCE)]

    def get(self, request):
        start, end = _dates(request)
        return Response(ReportService(request.user).summary(start, end))


class OrdersCsvView(APIView):
    permission_classes = [require_capability(Capability.EXPORT_DATA, FINANCE)]

    def get(self, request):
        start, end = _dates(request)
        text = ReportService(request.user).export_orders_csv(start, end)
        response = HttpResponse(text, content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="mak_finance_orders.csv"'
        return response
