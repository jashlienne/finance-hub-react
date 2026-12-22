from django.urls import path

from .views import (
    ExpenseCategoriesView, ExpenseListCreateView, ExpenseMonthlyCostsView, ExpenseVoidView, VendorListCreateView,
)

urlpatterns = [
    path("expenses/", ExpenseListCreateView.as_view()),
    path("expenses/categories/", ExpenseCategoriesView.as_view()),
    path("expenses/monthly-costs/", ExpenseMonthlyCostsView.as_view()),
    path("expenses/vendors/", VendorListCreateView.as_view()),
    path("expenses/<uuid:expense_id>/void/", ExpenseVoidView.as_view()),
]
