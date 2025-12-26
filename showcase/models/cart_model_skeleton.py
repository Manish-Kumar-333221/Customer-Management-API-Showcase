"""
S2Cart - Cart Model Skeleton
=============================

This is a simplified skeleton demonstrating the multi-store cart architecture.
Actual business logic and sensitive implementations are not included.

For interview discussions, this demonstrates:
- Multi-tenancy pattern (store-scoped carts)
- Aggregate calculations with properties
- Constraint management for uniqueness
- Decimal precision for financial calculations
"""

from django.db import models
from django.conf import settings


class Cart(models.Model):
    """
    Store-scoped shopping cart model.
    
    Multi-Tenancy Design:
    - Each user can have multiple carts (one per store)
    - Maximum carts per user is configurable
    - Carts are isolated by store_id
    
    Key Features:
    - Independent checkout per store
    - Store-specific coupon support
    - Expiration tracking for abandoned carts
    """
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='carts'
    )
    
    # Store identification
    store_id = models.CharField(
        max_length=100,
        help_text="Store identifier"
    )
    
    store_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Store display name"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Session tracking (for guest users)
    session_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Session identifier for guest users"
    )
    
    expires_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Cart expiration time"
    )
    
    # Coupon handling
    applied_coupon = models.CharField(max_length=50, blank=True, null=True)
    coupon_discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    def __str__(self):
        return f"Cart: {self.user.username} - {self.store_name or self.store_id}"
    
    @property
    def total_price(self):
        """Calculate total cart price including discounts"""
        # Server-side calculation - never trust client
        # Implementation details omitted
        pass
    
    @property
    def subtotal(self):
        """Calculate cart subtotal before discounts"""
        # Implementation details omitted
        pass
    
    @property
    def item_count(self):
        """Get total number of items in cart"""
        # Implementation details omitted
        pass
    
    @property
    def is_empty(self):
        """Check if cart is empty"""
        return not self.items.filter(is_saved_for_later=False).exists()
    
    def clear_cart(self):
        """Remove all items from cart"""
        # Implementation details omitted
        pass
    
    def apply_coupon(self, coupon_code, discount_amount):
        """Apply coupon to cart"""
        # Implementation details omitted
        pass
    
    @classmethod
    def get_or_create_cart(cls, user, store_id, store_name=None):
        """
        Get existing cart for store or create new one if allowed.
        
        Returns: (cart, created, error_message)
        """
        # Implementation details omitted
        pass
    
    class Meta:
        indexes = [
            models.Index(fields=['user', 'store_id']),
            models.Index(fields=['updated_at']),
            models.Index(fields=['session_id']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'store_id'],
                name='unique_user_store_cart'
            )
        ]


class CartItem(models.Model):
    """
    Individual item within a cart.
    
    Key Features:
    - Product variant support (JSON field)
    - Availability tracking
    - Save for later (wishlist) functionality
    - Stock validation
    """
    
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items'
    )
    
    # Product identification
    product_id = models.CharField(
        max_length=100,
        help_text="Product identifier"
    )
    
    product_name = models.CharField(max_length=255, blank=True, null=True)
    product_description = models.TextField(blank=True, null=True)
    product_image_url = models.URLField(blank=True, null=True)
    product_sku = models.CharField(max_length=100, blank=True, null=True)
    
    # Product variants (size, color, etc.)
    product_variant = models.JSONField(
        blank=True,
        null=True,
        help_text="Product variants (size, color, weight, etc.)"
    )
    
    # Pricing
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Price per unit"
    )
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    
    # Availability
    is_available = models.BooleanField(default=True)
    stock_quantity = models.PositiveIntegerField(blank=True, null=True)
    
    # Wishlist functionality
    is_saved_for_later = models.BooleanField(default=False)
    
    # Timestamps
    added_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.product_name or self.product_id} (x{self.quantity})"
    
    @property
    def total_price(self):
        """Calculate total price including discount"""
        # Server-side calculation with security validation
        # Implementation details omitted
        pass
    
    @property
    def is_in_stock(self):
        """Check if item is in stock"""
        if self.stock_quantity is None:
            return self.is_available
        return self.is_available and self.stock_quantity >= self.quantity
    
    class Meta:
        indexes = [
            models.Index(fields=['cart']),
            models.Index(fields=['product_id']),
            models.Index(fields=['is_saved_for_later']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['cart', 'product_id', 'product_variant'],
                name='unique_cart_product_variant'
            )
        ]
