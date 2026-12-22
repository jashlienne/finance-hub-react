from django.urls import include, path

urlpatterns = [
    path("", include("apps.finance.reports.api.urls")),
    path("", include("apps.finance.orders.api.urls")),
    path("", include("apps.finance.reconciliation.api.urls")),
    path("", include("apps.finance.payouts.api.urls")),
    path("", include("apps.finance.expenses.api.urls")),
    path("", include("apps.finance.approvals.api.urls")),
]
