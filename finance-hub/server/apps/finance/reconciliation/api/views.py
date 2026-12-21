from rest_framework import serializers
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.finance.hub.access import Capability
from apps.finance.reconciliation.domain import summarize_results
from apps.finance.reconciliation.presenters import entry_row
from apps.finance.reconciliation.providers import all_kits
from apps.finance.reconciliation.services import ReconciliationService
from apps.platform.core.api.permissions import require_capability
from apps.platform.core.enums import Module
from apps.platform.core.exceptions import ValidationDomainError

FINANCE = Module.FINANCE
MAX_UPLOAD_BYTES = 2 * 1024 * 1024


class ProviderListView(APIView):
    permission_classes = [require_capability(Capability.RECONCILE, FINANCE)]

    def get(self, request):
        return Response({"results": [{"provider": k.provider.value, "label": k.label,
                                      "required_columns": list(k.parser.required_columns)} for k in all_kits()]})


class WorkbenchView(APIView):
    permission_classes = [require_capability(Capability.RECONCILE, FINANCE)]

    def get(self, request, provider):
        kit, entries = ReconciliationService(request.user).workbench(
            provider, include_archived=request.query_params.get("archived") == "1")
        by_status = {}
        for e in entries:
            by_status[e.status] = by_status.get(e.status, 0) + 1
        return Response({"provider": kit.provider.value, "label": kit.label, "by_status": by_status,
                         "results": [entry_row(e) for e in entries]})


class ImportSerializer(serializers.Serializer):
    content = serializers.CharField(required=False, allow_blank=True)
    file = serializers.FileField(required=False)


class ImportView(APIView):
    permission_classes = [require_capability(Capability.IMPORT_STATEMENT, FINANCE)]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def post(self, request, provider):
        data = ImportSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        upload = data.validated_data.get("file")
        if upload is not None:
            if upload.size > MAX_UPLOAD_BYTES:
                raise ValidationDomainError("The file is larger than 2 MB.")
            text, name = upload.read().decode("utf-8-sig", errors="replace"), upload.name
        else:
            text, name = data.validated_data.get("content", ""), "pasted"
        imp, results = ReconciliationService(request.user).import_statement(provider, text, name)
        return Response({"import_id": str(imp.pk), "summary": summarize_results(results)}, status=201)


class ArchiveView(APIView):
    permission_classes = [require_capability(Capability.ARCHIVE_RECONCILED, FINANCE)]

    def post(self, request, provider):
        return Response({"archived": ReconciliationService(request.user).archive_reconciled(provider)})
