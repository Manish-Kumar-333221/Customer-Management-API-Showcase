"""
S2Cart - Payment Model Skeleton
================================

This is a simplified skeleton demonstrating the payment processing architecture.
Actual business logic, security implementations, and gateway integrations are not included.

For interview discussions, this demonstrates:
- Payment lifecycle tracking
- Multi-gateway support pattern
- Transaction audit logging
- Financial data precision handling
"""

from django.db import models
from django.conf import settings


class PaymentHistory(models.Model):
    """
    Central model to track all payment activities.
    
    Security Features:
    - Server-side amount calculation
    - Transaction verification with gateway
    - Anti-replay protection
    - Comprehensive audit logging
    
    Supported Statuses:
    - INITIATED: Payment request created
    - PENDING: Sent to gateway
    - PROCESSING: Being processed
    - COMPLETED: Successfully processed
    - FAILED: Payment failed
    - REFUNDED: Fully refunded
    - CANCELLED: Cancelled by user/system
    """
    
    STATUS_CHOICES = [
        ('INITIATED', 'Initiated'),
        ('PROCESSING', 'Processing'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('REFUNDED', 'Refunded'),
        ('PARTIALLY_REFUNDED', 'Partially Refunded'),
        ('CANCELLED', 'Cancelled'),
        ('PENDING', 'Pending'),
        ('EXPIRED', 'Expired')
    ]
    
    PAYMENT_TYPE_CHOICES = [
        ('CARD', 'Card Payment'),
        ('UPI', 'UPI Payment'),
        ('WALLET', 'Wallet Payment'),
        ('NET_BANKING', 'Net Banking'),
        ('COD', 'Cash on Delivery'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payment_history'
    )
    
    # Financial data with decimal precision
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Payment amount"
    )
    
    currency = models.CharField(max_length=3, default='INR')
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES
    )
    
    payment_type = models.CharField(
        max_length=25,
        choices=PAYMENT_TYPE_CHOICES
    )
    
    # Order reference
    order = models.ForeignKey(
        'Order',
        on_delete=models.SET_NULL,
        null=True,
        related_name='payments'
    )
    
    # Transaction identifiers
    transaction_id = models.CharField(max_length=100, unique=True)
    payment_gateway_order_id = models.CharField(max_length=100, null=True, blank=True)
    
    # Gateway information
    gateway_name = models.CharField(max_length=50, blank=True, null=True)
    gateway_transaction_id = models.CharField(max_length=100, blank=True, null=True)
    gateway_response = models.JSONField(blank=True, null=True)
    
    # Additional financial tracking
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    convenience_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Refund tracking
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    refund_reason = models.TextField(blank=True, null=True)
    refund_processed_at = models.DateTimeField(blank=True, null=True)
    
    # Additional tracking
    description = models.TextField(blank=True, null=True)
    failure_reason = models.TextField(blank=True, null=True)
    retry_count = models.PositiveIntegerField(default=0)
    expires_at = models.DateTimeField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.transaction_id} ({self.status})"
    
    @property
    def is_successful(self):
        return self.status == 'COMPLETED'
    
    @property
    def is_refundable(self):
        return self.status == 'COMPLETED' and self.refund_amount < self.amount
    
    @property
    def net_amount(self):
        """Calculate net amount after refunds"""
        return self.amount - self.refund_amount
    
    @property
    def can_retry(self):
        """Check if payment can be retried"""
        return self.status in ['FAILED', 'EXPIRED'] and self.retry_count < 3
    
    class Meta:
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['transaction_id']),
            models.Index(fields=['created_at']),
            models.Index(fields=['gateway_name']),
        ]
        ordering = ['-created_at']


class PaymentTransaction(models.Model):
    """
    Detailed transaction log for each payment attempt.
    
    Purpose:
    - Audit trail for all payment operations
    - Debug failed payments
    - Compliance and reporting
    """
    
    payment = models.ForeignKey(
        PaymentHistory,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    
    action = models.CharField(max_length=50)  # e.g., 'authorization', 'capture', 'refund'
    status = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    gateway_response = models.JSONField(null=True)
    error_message = models.TextField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['payment', 'action']),
            models.Index(fields=['created_at'])
        ]


class CardPaymentMethod(models.Model):
    """
    Saved card payment method.
    
    Security Note:
    - Only last 4 digits are stored
    - Full card details are tokenized at gateway
    - PCI-DSS compliant implementation
    """
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='card_payment_methods'
    )
    
    card_type = models.CharField(max_length=20)  # VISA, Mastercard, etc.
    last_four = models.CharField(max_length=4)
    expiry_month = models.CharField(max_length=2)
    expiry_year = models.CharField(max_length=4)
    card_holder_name = models.CharField(max_length=255)
    card_nickname = models.CharField(max_length=50, blank=True)
    
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [models.Index(fields=['user', 'card_type'])]


class UPIPaymentMethod(models.Model):
    """
    Saved UPI payment method.
    """
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='upi_payment_methods'
    )
    
    upi_id = models.CharField(max_length=255)
    upi_nickname = models.CharField(max_length=50, blank=True)
    
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [models.Index(fields=['user', 'upi_id'])]
