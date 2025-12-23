from django.urls import path
from orders import views

urlpatterns = [
    path("create/", views.OrderCreateAPIView.as_view()),
    path("getAllOrders/", views.OrderListAPIView.as_view()),
    path("<str:order_id>/status/", views.OrderStatusUpdateAPIView.as_view()),
]
