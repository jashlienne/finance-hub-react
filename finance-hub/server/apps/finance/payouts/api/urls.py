from django.urls import path

from .views import BatchListCreateView, BatchReleaseView, BatchSubmitView, PartnerPayablesView

urlpatterns = [
    path("payouts/payables/", PartnerPayablesView.as_view()),
    path("payouts/batches/", BatchListCreateView.as_view()),
    path("payouts/batches/<uuid:batch_id>/submit/", BatchSubmitView.as_view()),
    path("payouts/batches/<uuid:batch_id>/release/", BatchReleaseView.as_view()),
]
