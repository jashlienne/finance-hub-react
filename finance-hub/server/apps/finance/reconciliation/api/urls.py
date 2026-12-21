from django.urls import path

from .views import ArchiveView, ImportView, ProviderListView, WorkbenchView

urlpatterns = [
    path("reconciliation/providers/", ProviderListView.as_view()),
    path("reconciliation/<str:provider>/", WorkbenchView.as_view()),
    path("reconciliation/<str:provider>/import/", ImportView.as_view()),
    path("reconciliation/<str:provider>/archive/", ArchiveView.as_view()),
]
