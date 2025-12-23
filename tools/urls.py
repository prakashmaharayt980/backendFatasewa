from django.urls import path
from tools import views

urlpatterns = [
    path("banners/list", views.BannerListAPIView.as_view()),
    path("banners/create", views.BannerCreateAPIView.as_view()),
    path("banners/<str:pk>/", views.BannerFindByIdAPIView.as_view()),
    path("banners/<str:pk>/update", views.BannerUpdateAPIView.as_view()),
    path("banners/<str:pk>/delete", views.BannerDeleteAPIView.as_view()),


    path("faqs/list",views.FAQListAPIView.as_view(),name='faq-list'),
    path("faqs/create",views.FAQCreateAPIView.as_view(),name='faq-create'),
    # path("faqs/<str:pk>/findById",views.F),
    path("faqs/<str:pk/edit",views.FAQUpdateAPIView.as_view(),name='faq-update'),
    path("faqs/<str:pk>/delete",views.FAQDeleteAPIView.as_view(),name='faq-delete'),
    
    path("paymentGateways/list", views.PaymentGatewayListAPIView.as_view(),name='payment-gateways'),
    path("paymentGateways/create", views.PaymentGatewayCreateAPIView.as_view(),name='payment-gateways-create'),
    path("paymentGateways/<int:pk>/findById/", views.PaymentGatewayDetailAPIView.as_view(),name='payment-gateways-detail'),
    path("paymentGateways/<int:pk>/update", views.PaymentGatewayUpdateAPIView.as_view(),name='payment-gateways-update'),
    path("paymentGateways/<int:pk>/delete", views.PaymentGatewayDeleteAPIView.as_view(),name='payment-gateways-delete'),

    path("emiBanks/list", views.EMIBankListAPIView.as_view(),name='emi-banks-list'),
    path("emiBanks/create", views.EMIBankCreateAPIView.as_view(),name='emi-banks-create'),
    path("emiBanks/<int:pk>/findById/", views.EMIBankDetailAPIView.as_view(),name='emi-banks-by-id'),
    path("emiBanks/<int:pk>/update", views.EMIBankUpdateAPIView.as_view(),name='emi-banks-update'),
    path("emiBanks/<int:pk>/delete", views.EMIBankDeleteAPIView.as_view(),name='emi-banks-delete'),
]