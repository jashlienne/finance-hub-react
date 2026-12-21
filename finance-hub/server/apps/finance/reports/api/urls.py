from django.urls import path

from .views import OrdersCsvView, SummaryView

urlpatterns = [
    path("summary/", SummaryView.as_view()),
    path("reports/orders.csv", OrdersCsvView.as_view()),
]
