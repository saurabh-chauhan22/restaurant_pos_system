from django.urls import reverse_lazy
from rolepermissions.decorators import has_permission_decorator
from django.utils.decorators import method_decorator
from django.views.generic.edit import CreateView
from django.contrib.messages.views import SuccessMessageMixin
from datetime import datetime
from decimal import Decimal
from django.utils import timezone
from django.db.models import Sum, Count, Avg

from .models import Payment
from .forms.payment_form import PaymentForm
from orders.models import Customer, Order

__all__ = [
    "PaymentsView",
]


@method_decorator(has_permission_decorator('take_payment'), name='dispatch')
class PaymentsView(SuccessMessageMixin, CreateView):
    model = Payment
    form_class = PaymentForm
    template_name = 'payments.html'
    success_url = reverse_lazy('payments:payments_view')

    def get_context_data(self, **kwargs):
        """Provide context data for the payment template"""
        context = super().get_context_data(**kwargs)


        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = timezone.now()


        todays_payments = Payment.objects.filter(
            paid_at__range=[today_start, today_end]
        )


        context['todays_payment_count'] = todays_payments.count()
        context['todays_revenue'] = todays_payments.aggregate(
            total=Sum('total')
        )['total'] or Decimal('0.00')


        avg_transaction = todays_payments.aggregate(
            avg=Avg('total')
        )['avg']
        context['average_transaction'] = avg_transaction.quantize(Decimal('0.01')) if avg_transaction else Decimal(
            '0.00')

        # Recent payments
        context['recent_payments'] = Payment.objects.select_related(
            'customer'
        ).prefetch_related(
            'orders'
        ).order_by('-paid_at')[:10]


        payment_methods = todays_payments.values('method').annotate(
            total=Sum('total'),
            count=Count('id')
        )


        method_stats = {
            'cash': {'total': Decimal('0.00'), 'count': 0},
            'credit_card': {'total': Decimal('0.00'), 'count': 0},
            'debit_card': {'total': Decimal('0.00'), 'count': 0},
            'mobile_payment': {'total': Decimal('0.00'), 'count': 0},
        }


        for method in payment_methods:
            method_key = method['method']
            if method_key in method_stats:
                method_stats[method_key]['total'] = method['total'] or Decimal('0.00')
                method_stats[method_key]['count'] = method['count']


        context['cash_total'] = method_stats['cash']['total']
        context['cash_count'] = method_stats['cash']['count']
        context['credit_total'] = method_stats['credit_card']['total']
        context['credit_count'] = method_stats['credit_card']['count']
        context['debit_total'] = method_stats['debit_card']['total']
        context['debit_count'] = method_stats['debit_card']['count']
        context['mobile_total'] = method_stats['mobile_payment']['total']
        context['mobile_count'] = method_stats['mobile_payment']['count']

        return context

    def get_success_message(self, cleaned_data):

        return f'Payment of ${self.object.total} processed successfully for {self.object.customer.customer_name}'

    def form_invalid(self, form):

        from django.contrib import messages

        for field, errors in form.errors.items():
            for error in errors:
                if field == '__all__':
                    messages.error(self.request, str(error))
                else:
                    field_label = form.fields[field].label if field in form.fields else field
                    messages.error(self.request, f'{field_label}: {error}')

        return super().form_invalid(form)