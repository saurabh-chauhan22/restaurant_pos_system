from django.db import models
from orders.models import Customer
from orders.models import Order
from django.db.models import Sum
class Payment(models.Model):
    """Single payment that can cover multiple orders"""
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name='payments',
        help_text="Customer making the payment"
    )
    # Multiple orders can be linked to this payment via reverse relationship
    # Access via payment.orders.all()
    
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Sum of all orders before tax and gratuity"
    )
    tax = models.DecimalField(max_digits=10, decimal_places=2)
    gratuity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text="Tip amount"
    )
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Subtotal + tax + gratuity"
    )
    method = models.CharField(
        max_length=50,
        choices=[
            ('cash', 'Cash'),
            ('credit_card', 'Credit Card'),
            ('debit_card', 'Debit Card'),
            ('mobile_payment', 'Mobile Payment'),
        ],
        help_text="Payment method used"
    )
    transaction_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="External transaction reference"
    )
    paid_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-paid_at']
        db_table = 'payment'
    
    def __str__(self):
        order_count = self.orders.count()
        return f"Payment {self.id} - {order_count} order(s)"
    
    def save(self, *args, **kwargs):
        """Auto-calculate total before saving"""
        self.total = self.subtotal + self.tax + self.gratuity
        super().save(*args, **kwargs)
    
    def calculate_combined_subtotal(self):
        """Calculate subtotal from all linked orders"""
        
        total = Sum(order.calculate_subtotal() for order in self.orders.all())
        return total

class OrderPayment(models.Model):
    """Link table connecting orders to payment (Many-to-One)"""
    order = models.OneToOneField(
        Order,
        on_delete=models.PROTECT,
        related_name='order_payment',
        help_text="Individual order"
    )
    payment = models.ForeignKey(
        Payment,
        on_delete=models.PROTECT,
        related_name='orders',
        help_text="Payment that includes this order"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
        verbose_name = "Order Payment Link"
        verbose_name_plural = "Order Payment Links"
        db_table = 'order_payment'
    
    def __str__(self):
        return f"Order {self.order.order_number} → Payment {self.payment.pk}"