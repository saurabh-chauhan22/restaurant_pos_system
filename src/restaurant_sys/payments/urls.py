from django.urls import path
from . import views

urlpatterns = [
    path("", views.PaymentsView.as_view(), name="payments"),
    path("split/", views.SplitPaymentView.as_view(), name="split_payment"),
    path("receipt/<int:pk>/", views.ReceiptView.as_view(), name="receipt_view"),
    path("receipt/<int:pk>/print/", views.ReceiptPrintView.as_view(), name="receipt_print"),
]

