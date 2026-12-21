from django.urls import path

from .views import OrderCreateView, OrderListView, OrderPreviewView

urlpatterns = [
    path("orders/", OrderListView.as_view()),
    path("orders/preview/", OrderPreviewView.as_view()),
    path("orders/record/", OrderCreateView.as_view()),
]
