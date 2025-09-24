# payments/urls.py
from django.urls import path
from .views import ProcessMpesaPaymentView, VerifyMpesaPaymentView, RetryMpesaPaymentView

urlpatterns = [
    path('mpesa/process/', ProcessMpesaPaymentView.as_view(), name='process_mpesa_payment'),
    path('mpesa/verify/', VerifyMpesaPaymentView.as_view(), name='verify_mpesa_payment'),
    path('mpesa/retry/', RetryMpesaPaymentView.as_view(), name='retry_mpesa_payment'),
]