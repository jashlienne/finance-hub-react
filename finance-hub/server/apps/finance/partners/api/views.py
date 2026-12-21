from rest_framework.response import Response
from rest_framework.views import APIView

from apps.finance.hub.access import Capability
from apps.finance.partners.models import Partner
from apps.platform.core.api.permissions import require_capability
from apps.platform.core.enums import Module


class PartnerListView(APIView):
    """Dropdown data (chefs / merchants). Never returns bank numbers."""

    permission_classes = [require_capability(Capability.VIEW_TRANSACTIONS, Module.FINANCE)]

    def get(self, request):
        rows = [{"id": str(p.pk), "display_name": p.display_name, "partner_type": p.partner_type}
                for p in Partner.objects.filter(is_active=True).order_by("display_name")]
        return Response({"results": rows})
