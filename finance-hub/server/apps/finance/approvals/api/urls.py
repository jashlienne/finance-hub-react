from django.urls import path  # pyright: ignore[reportMissingModuleSource]

from .views import ApprovalDecideView, ApprovalListView

urlpatterns = [
    path("approvals/", ApprovalListView.as_view()),
    path("approvals/<uuid:approval_id>/decide/", ApprovalDecideView.as_view()),
]