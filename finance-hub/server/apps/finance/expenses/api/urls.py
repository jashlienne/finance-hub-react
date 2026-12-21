from django.urls import path

from .views import ExpenseListCreateView, ExpenseVoidView

urlpatterns = [
    path("expenses/", ExpenseListCreateView.as_view()),
    path("expenses/<uuid:expense_id>/void/", ExpenseVoidView.as_view()),
]
