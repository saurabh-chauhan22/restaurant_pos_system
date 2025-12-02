from django.urls import reverse_lazy, reverse
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from rolepermissions.decorators import has_permission_decorator
from django.utils.decorators import method_decorator
from django.views.generic.edit import CreateView
from django.views.generic import DetailView
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from decimal import Decimal
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from django.http import HttpResponse

from .models import Payment
from .models.payment import OrderPayment
from .forms.payment_form import PaymentForm
from .forms.split_payment_form import SplitPaymentForm
from orders.models import Customer, Order
from reports.models import Receipt

__all__ = [
    "PaymentsView",
    "SplitPaymentView",
    "ReceiptView",
    "ReceiptPrintView",
]


@method_decorator(has_permission_decorator('take_payment'), name='dispatch')
class PaymentsView(SuccessMessageMixin, CreateView):
    model = Payment
    form_class = PaymentForm
    template_name = 'payments.html'
    success_url = reverse_lazy('payments')

    def get_form_kwargs(self):
        """Pass customer parameter to form if present in URL"""
        kwargs = super().get_form_kwargs()
        if 'customer' in self.request.GET:
            if 'initial' not in kwargs:
                kwargs['initial'] = {}
            kwargs['initial']['customer'] = self.request.GET.get('customer')
        return kwargs

    def get_context_data(self, **kwargs):
        """Provide context data for the payment template"""
        context = super().get_context_data(**kwargs)

        # Get today's date range
        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = timezone.now()

        # Get today's payments
        todays_payments = Payment.objects.filter(
            paid_at__range=[today_start, today_end]
        )

        # Today's statistics
        context['todays_payment_count'] = todays_payments.count()
        context['todays_revenue'] = todays_payments.aggregate(
            total=Sum('total')
        )['total'] or Decimal('0.00')

        # Average transaction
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

        # Payment method breakdown
        payment_methods = todays_payments.values('method').annotate(
            total=Sum('total'),
            count=Count('id')
        )

        # Initialize all methods to 0
        method_stats = {
            'cash': {'total': Decimal('0.00'), 'count': 0},
            'credit_card': {'total': Decimal('0.00'), 'count': 0},
            'debit_card': {'total': Decimal('0.00'), 'count': 0},
            'mobile_payment': {'total': Decimal('0.00'), 'count': 0},
        }

        # Update with actual values
        for method in payment_methods:
            method_key = method['method']
            if method_key in method_stats:
                method_stats[method_key]['total'] = method['total'] or Decimal('0.00')
                method_stats[method_key]['count'] = method['count']

        # Add to context
        context['cash_total'] = method_stats['cash']['total']
        context['cash_count'] = method_stats['cash']['count']
        context['credit_total'] = method_stats['credit_card']['total']
        context['credit_count'] = method_stats['credit_card']['count']
        context['debit_total'] = method_stats['debit_card']['total']
        context['debit_count'] = method_stats['debit_card']['count']
        context['mobile_total'] = method_stats['mobile_payment']['total']
        context['mobile_count'] = method_stats['mobile_payment']['count']

        return context

    def form_valid(self, form):
        """Handle valid form submission with transaction and receipt generation"""
        with transaction.atomic():
            # Save the payment
            response = super().form_valid(form)

            # Create OrderPayment links for selected orders
            orders = form.cleaned_data.get('orders')
            if orders:
                for order in orders:
                    OrderPayment.objects.create(
                        order=order,
                        payment=self.object
                    )
            
            # Generate receipt
            receipt = Receipt.objects.create(
                receipt_number=f'REC-{self.object.id:06d}',
                total_cost=self.object.total,
                payment=self.object
            )
            
            # Add receipt ID to success message
            messages.success(
                self.request,
                f'Payment processed! <a href="{reverse("receipt_view", kwargs={"pk": receipt.id})}" class="alert-link">View Receipt</a>',
                extra_tags='safe'
            )

            return response

    def get_success_message(self, cleaned_data):
        """Customize success message"""
        orders_count = cleaned_data.get('orders').count() if cleaned_data.get('orders') else 0
        return f'Payment of ${self.object.total} processed successfully for {self.object.customer.customer_name} ({orders_count} order(s))'

    def form_invalid(self, form):
        """Handle invalid form - add error messages"""
        from django.contrib import messages

        for field, errors in form.errors.items():
            for error in errors:
                if field == '__all__':
                    messages.error(self.request, str(error))
                else:
                    field_label = form.fields[field].label if field in form.fields else field
                    messages.error(self.request, f'{field_label}: {error}')

        return super().form_invalid(form)

    def get_form_kwargs(self):
        """Include customer ID from query params so unpaid orders load correctly"""
        kwargs = super().get_form_kwargs()

        # Handle ?customer=<id> from GET request
        customer_id = self.request.GET.get('customer')
        if customer_id:
            # Pass it in form data so PaymentForm picks it up
            data = kwargs.get('data', None)
            if data is None:
                # For GET requests
                kwargs['data'] = {'customer': customer_id}
            else:
                # For POST, preserve existing form data
                mutable = data._mutable
                data._mutable = True
                data['customer'] = customer_id
                data._mutable = mutable
        return kwargs


@method_decorator(has_permission_decorator('take_payment'), name='dispatch')
class SplitPaymentView(View):
    """Handle split payments across multiple payment methods"""
    template_name = 'split_payment.html'
    
    def get(self, request):
        form = SplitPaymentForm(initial={'customer': request.GET.get('customer')})
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        form = SplitPaymentForm(request.POST)
        
        if form.is_valid():
            with transaction.atomic():
                customer = form.cleaned_data['customer']
                orders = form.cleaned_data['orders']
                subtotal = form.cleaned_data['subtotal']
                tax = form.cleaned_data['tax']
                gratuity = form.cleaned_data['gratuity']
                payment_splits = form.cleaned_data['payment_splits']
                
                # Create a payment for each split
                created_payments = []
                receipt_ids = []
                
                for i, split in enumerate(payment_splits, 1):
                    # Calculate proportional amounts for multi-payment scenario
                    # For simplicity, split tax and gratuity equally
                    split_tax = tax / len(payment_splits)
                    split_gratuity = gratuity / len(payment_splits)
                    split_subtotal = subtotal / len(payment_splits)
                    
                    payment = Payment.objects.create(
                        customer=customer,
                        subtotal=split_subtotal,
                        tax=split_tax,
                        gratuity=split_gratuity,
                        total=split['amount'],
                        method=split['method'],
                        transaction_id=split.get('transaction_id', f'SPLIT-{i}')
                    )
                    created_payments.append(payment)
                    
                    # Link orders to first payment only (to avoid duplicate linking)
                    if i == 1 and orders:
                        for order in orders:
                            OrderPayment.objects.create(
                                order=order,
                                payment=payment
                            )
                    
                    # Generate receipt for each payment
                    receipt = Receipt.objects.create(
                        receipt_number=f'REC-{payment.id:06d}',
                        total_cost=payment.total,
                        payment=payment
                    )
                    receipt_ids.append(receipt.id)
                
                messages.success(
                    request,
                    f'Split payment processed! {len(payment_splits)} payments created. '
                    f'<a href="{reverse("receipt_view", kwargs={"pk": receipt_ids[0]})}" class="alert-link">View Receipt</a>',
                    extra_tags='safe'
                )
                
                return redirect('payments')
        
        return render(request, self.template_name, {'form': form})


@method_decorator(has_permission_decorator('take_payment'), name='dispatch')
class ReceiptView(DetailView):
    """Display receipt details"""
    model = Receipt
    template_name = 'receipt.html'
    context_object_name = 'receipt'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        receipt = self.get_object()
        context['bill_details'] = receipt.get_complete_bill_details()
        return context


@method_decorator(has_permission_decorator('take_payment'), name='dispatch')
class ReceiptPrintView(DetailView):
    """Print-friendly receipt view"""
    model = Receipt
    template_name = 'receipt_print.html'
    context_object_name = 'receipt'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        receipt = self.get_object()
        context['bill_details'] = receipt.get_complete_bill_details()
        return context

