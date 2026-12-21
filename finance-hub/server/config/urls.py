from django.contrib import admin
from django.urls import include, path

from apps.platform.core.api.health import health

# NOTE: do not register ledger or audit models in the Django admin.
urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health),
    path("api/v1/auth/", include("apps.platform.accounts.api.urls")),
    path("api/v1/finance/", include("apps.finance.hub.urls")),
    # path("api/v1/crm/", include("apps.crm....")),   # CRM/ITSM mount here, reusing apps.platform
]
