from django.db import models

from orders.models import Customer
from payments.models import Payment
from authentication.models import Employee

class Receipt(models.Model):
    receipt_number = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, help_text="Total cost on the receipt")
    payment = models.OneToOneField(
        Payment,
        on_delete=models.CASCADE 
    )
    
    class Meta:
        db_table = 'receipt'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Receipt {self.receipt_number}"
    
    def get_complete_bill_details(self):
        """Get all orders, items, and payment details for receipt printing"""
        orders_data = []
        for order_payment in self.payment.orders.all():
            order = order_payment.order
            orders_data.append({
                'order_number': order.order_number,
                'order_time': order.created_at,
                'items': list(order.items.all()),
                'subtotal': order.calculate_subtotal(),
            })
        
        return {
            'receipt_number': self.receipt_number,
            'customer': self.payment.customer,
            'orders': orders_data,
            'subtotal': self.payment.subtotal,
            'tax': self.payment.tax,
            'gratuity': self.payment.gratuity,
            'total': self.payment.total,
            'payment_method': self.payment.method,
            'payment_date': self.payment.paid_at,
            'generated_at': self.generated_at,
        }
