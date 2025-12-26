"""
S2Cart - User Model Skeleton
=============================

This is a simplified skeleton demonstrating the user model structure.
Actual business logic and sensitive implementations are not included.

For interview discussions, this demonstrates:
- Django's AbstractUser extension pattern
- Field validation with Django validators
- Database indexing strategy
- Constraint management
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator


class User(AbstractUser):
    """
    Extended User model with e-commerce specific fields.
    
    Key Design Decisions:
    - Email is unique and used as primary identifier alongside username
    - Phone number stored separately from country code for international support
    - Verification status tracked for email confirmation flow
    - Account lockout mechanism for brute-force protection
    """
    
    # Phone validation - exactly 10 digits (Indian format)
    phone_regex = RegexValidator(
        regex=r'^\d{10}$',
        message="Phone number must be exactly 10 digits."
    )
    
    # Country code validation
    country_code_regex = RegexValidator(
        regex=r'^\+\d{1,4}$',
        message="Country code must start with + and be 1-4 digits."
    )
    
    # Override email to make it unique
    email = models.EmailField(
        unique=True,
        help_text='Required. Enter a valid email address.',
    )
    
    # Phone fields with validation
    phone_number = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        validators=[phone_regex],
        help_text="10-digit phone number without country code"
    )
    
    country_code = models.CharField(
        max_length=5,
        blank=True,
        null=True,
        validators=[country_code_regex],
        default='+91',
        help_text="Country code with + prefix"
    )
    
    # Profile fields
    profile_image = models.ImageField(
        upload_to='profile_images/',
        blank=True,
        null=True
    )
    
    date_of_birth = models.DateField(
        blank=True,
        null=True
    )
    
    gender = models.CharField(
        max_length=20,
        choices=[
            ('MALE', 'Male'),
            ('FEMALE', 'Female'),
            ('OTHER', 'Other'),
            ('PREFER_NOT_TO_SAY', 'Prefer not to say')
        ],
        blank=True,
        null=True
    )
    
    # User preferences
    preferred_language = models.CharField(
        max_length=10,
        choices=[
            ('EN', 'English'),
            ('HI', 'Hindi'),
            # Additional languages...
        ],
        default='EN'
    )
    
    # Notification preferences
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)
    
    # Verification status
    is_verified = models.BooleanField(default=False)
    verification_token = models.CharField(max_length=128, blank=True, null=True)
    
    # Security fields
    failed_login_attempts = models.PositiveIntegerField(default=0)
    is_locked = models.BooleanField(default=False)
    locked_until = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['username']),
            models.Index(fields=['email']),
            models.Index(fields=['phone_number']),
            models.Index(fields=['is_verified']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['country_code', 'phone_number'],
                condition=models.Q(phone_number__isnull=False),
                name='unique_country_phone_number'
            )
        ]
    
    def lock_account(self, minutes=30):
        """Lock account after failed login attempts"""
        # Implementation details omitted
        pass
    
    def reset_login_attempts(self):
        """Reset failed login counter on successful login"""
        # Implementation details omitted
        pass
    
    @property
    def full_name(self):
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}".strip() or self.username
