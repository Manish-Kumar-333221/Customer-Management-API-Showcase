# S2Cart – System Design Overview

> **Note:** Full implementation is private due to production deployment; architectural overview and sample code available on request.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![Django](https://img.shields.io/badge/Django-4.x-green.svg)](https://djangoproject.com)
[![DRF](https://img.shields.io/badge/DRF-3.x-red.svg)](https://django-rest-framework.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)](https://postgresql.org)

## 📋 Table of Contents

1. [Problem Statement](#-problem-statement)
2. [High-Level Architecture](#-high-level-architecture)
3. [Multi-Tenancy Approach](#-multi-tenancy-approach)
4. [Database Schema](#-database-schema)
5. [Security Measures](#-security-measures)
6. [Deployment Pipeline](#-deployment-pipeline)
7. [Tech Stack](#-tech-stack)
8. [Project Structure](#-project-structure)
9. [Sample Code](#-sample-code)

---

## 🎯 Problem Statement

S2Cart is a **multi-store e-commerce platform** designed to solve the following challenges:

### Business Challenges
- **Multi-Store Shopping**: Users need to shop from multiple stores simultaneously while maintaining separate carts
- **Secure Payments**: Integration with multiple Indian payment gateways (Paytm, PhonePe) with fraud protection
- **Mobile-First Experience**: Optimized API responses for Android/iOS applications with minimal latency
- **Scalability**: Handle high concurrent users during flash sales and peak shopping hours

### Technical Challenges
- **Session Management**: Secure multi-device login with session tracking and remote logout
- **Real-time Inventory**: Prevent overselling with atomic cart operations
- **Payment Security**: PCI-compliant payment processing with multi-layer verification
- **Rate Limiting**: Protect against abuse while maintaining good user experience

---

## 🏗 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Android App │  │   iOS App    │  │   Web App    │  │  Admin Panel │     │
│  │  (Kotlin)    │  │   (Swift)    │  │   (React)    │  │   (Django)   │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                 │                 │                 │              │
│         └─────────────────┼─────────────────┼─────────────────┘              │
│                           │                 │                                │
│                           ▼                 ▼                                │
└─────────────────────────────────────────────────────────────────────────────┘
                            │                 │
                            ▼                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API GATEWAY                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                        NGINX / Cloud Load Balancer                   │    │
│  │  • SSL Termination  • Rate Limiting  • Request Routing  • Caching   │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           APPLICATION LAYER                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    Django REST Framework API                         │    │
│  │                                                                      │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌────────────┐  │    │
│  │  │    Auth     │  │    Cart     │  │   Payment   │  │   Order    │  │    │
│  │  │   Service   │  │   Service   │  │   Service   │  │  Service   │  │    │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └────────────┘  │    │
│  │                                                                      │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌────────────┐  │    │
│  │  │   Address   │  │   Search    │  │   Support   │  │   User     │  │    │
│  │  │   Service   │  │   Service   │  │   Service   │  │  Service   │  │    │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └────────────┘  │    │
│  │                                                                      │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
│  ┌────────────────────────┐  ┌────────────────────────┐                     │
│  │   Security Middleware  │  │   Custom Middleware     │                     │
│  │  • IP Throttling       │  │  • GZip Compression     │                     │
│  │  • Security Audit      │  │  • API Versioning       │                     │
│  │  • Session Security    │  │  • Cache Management     │                     │
│  └────────────────────────┘  └────────────────────────┘                     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                             DATA LAYER                                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐              │
│  │   PostgreSQL    │  │     Redis       │  │  Cloud Storage  │              │
│  │   (Primary DB)  │  │   (Cache/Queue) │  │  (Media Files)  │              │
│  │                 │  │                 │  │                 │              │
│  │  • Users        │  │  • Sessions     │  │  • Profile Imgs │              │
│  │  • Orders       │  │  • Rate Limits  │  │  • Attachments  │              │
│  │  • Payments     │  │  • API Cache    │  │  • Documents    │              │
│  │  • Carts        │  │  • Queues       │  │                 │              │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘              │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          EXTERNAL SERVICES                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐              │
│  │  Payment Gates  │  │  Email Service  │  │   Monitoring    │              │
│  │                 │  │                 │  │                 │              │
│  │  • Paytm        │  │  • SMTP Server  │  │  • Sentry       │              │
│  │  • PhonePe      │  │  • Templates    │  │  • Logging      │              │
│  │  • UPI          │  │  • OTP Delivery │  │  • Alerts       │              │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘              │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility |
|-----------|---------------|
| **API Gateway** | SSL termination, rate limiting, load balancing, request routing |
| **Auth Service** | User registration, JWT/Token auth, session management, password reset |
| **Cart Service** | Multi-store cart management, item operations, coupon handling |
| **Payment Service** | Payment initiation, callback handling, transaction verification |
| **Order Service** | Order creation, status tracking, cancellation/returns |
| **Address Service** | Address CRUD, default address management, geo-location |
| **Search Service** | Search history tracking, recent searches |
| **Support Service** | Ticket management, chat system |

---

## 🏢 Multi-Tenancy Approach

S2Cart implements a **Multi-Store Cart Architecture** that allows users to shop from multiple stores simultaneously.

### Design Pattern: Store-Scoped Carts

```
┌─────────────────────────────────────────────────────────────────┐
│                          USER: john_doe                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │   Cart #1       │  │   Cart #2       │  │   Cart #3       │  │
│  │   Store: A      │  │   Store: B      │  │   Store: C      │  │
│  │                 │  │                 │  │                 │  │
│  │  ┌───────────┐  │  │  ┌───────────┐  │  │  ┌───────────┐  │  │
│  │  │  Item 1   │  │  │  │  Item 1   │  │  │  │  Item 1   │  │  │
│  │  │  Item 2   │  │  │  │  Item 2   │  │  │  │  Item 2   │  │  │
│  │  │  Item 3   │  │  │  └───────────┘  │  │  └───────────┘  │  │
│  │  └───────────┘  │  │                 │  │                 │  │
│  │                 │  │  Subtotal: ₹500 │  │  Subtotal: ₹300 │  │
│  │  Subtotal: ₹750 │  │  Coupon: -₹50   │  │                 │  │
│  │                 │  │  Total: ₹450    │  │  Total: ₹300    │  │
│  │  Total: ₹750    │  │                 │  │                 │  │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘  │
│                                                                  │
│  Maximum Carts per User: 5 (Configurable)                        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Key Features

1. **Store Isolation**: Each cart is scoped to a specific store
2. **Cart Limits**: Configurable maximum carts per user (default: 5)
3. **Independent Checkout**: Each cart can be checked out separately
4. **Coupon per Cart**: Store-specific coupons can be applied to individual carts
5. **Save for Later**: Items can be moved to "saved for later" within each cart

### Implementation Highlights

```python
# Simplified model structure (not actual business logic)
class Cart:
    user           # Foreign key to User
    store_id       # Store identifier
    store_name     # Store display name
    applied_coupon # Coupon code
    coupon_discount # Discount amount
    
    # Constraint: unique_together = ['user', 'store_id']

class CartItem:
    cart           # Foreign key to Cart
    product_id     # Product identifier
    product_variant # JSON field for variants (size, color, etc.)
    quantity       # Item quantity
    unit_price     # Price per unit
    discount_amount # Item-level discount
    is_saved_for_later # Wishlist flag
```

### Data Flow

```
User adds item to cart
        │
        ▼
┌───────────────────────────┐
│ Check if cart exists for  │
│ this store + user combo   │
└───────────────────────────┘
        │
   ┌────┴────┐
   │         │
   ▼         ▼
Exists    Not Exists
   │         │
   │         ▼
   │    ┌───────────────────┐
   │    │ Check cart limit  │
   │    │ (max 5 per user)  │
   │    └───────────────────┘
   │              │
   │         ┌────┴────┐
   │         │         │
   │         ▼         ▼
   │      Allowed    Denied
   │         │         │
   │         ▼         ▼
   │    Create new   Return
   │    cart         error
   │         │
   └────┬────┘
        │
        ▼
┌───────────────────────────┐
│ Add/Update item in cart   │
│ (merge if same product)   │
└───────────────────────────┘
        │
        ▼
┌───────────────────────────┐
│ Recalculate cart totals   │
│ (server-side only)        │
└───────────────────────────┘
```

---

## 🗄 Database Schema

### Entity Relationship Diagram (Simplified)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           DATABASE SCHEMA (HIGH-LEVEL)                       │
└─────────────────────────────────────────────────────────────────────────────┘

┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│     User     │       │   Address    │       │  JWTSession  │
├──────────────┤       ├──────────────┤       ├──────────────┤
│ id           │──┐    │ id           │       │ id           │
│ username     │  │    │ user_id (FK) │◄──┐   │ user_id (FK) │◄──┐
│ email        │  │    │ contact_name │   │   │ jti          │   │
│ phone_number │  │    │ street_addr  │   │   │ device_type  │   │
│ is_verified  │  │    │ city, state  │   │   │ device_id    │   │
│ is_locked    │  │    │ pin_code     │   │   │ ip_address   │   │
│ ...          │  │    │ is_default   │   │   │ expires_at   │   │
└──────────────┘  │    └──────────────┘   │   └──────────────┘   │
                  │                        │                      │
                  │    ┌──────────────┐   │   ┌──────────────┐   │
                  │    │     Cart     │   │   │ ExpiringToken│   │
                  │    ├──────────────┤   │   ├──────────────┤   │
                  ├───►│ id           │   │   │ key (PK)     │   │
                  │    │ user_id (FK) │◄──┤   │ user_id (FK) │◄──┤
                  │    │ store_id     │   │   │ device_type  │   │
                  │    │ store_name   │   │   │ expiry       │   │
                  │    │ coupon_code  │   │   └──────────────┘   │
                  │    └──────┬───────┘   │                      │
                  │           │           │                      │
                  │           ▼           │                      │
                  │    ┌──────────────┐   │                      │
                  │    │   CartItem   │   │                      │
                  │    ├──────────────┤   │                      │
                  │    │ id           │   │                      │
                  │    │ cart_id (FK) │   │                      │
                  │    │ product_id   │   │                      │
                  │    │ quantity     │   │                      │
                  │    │ unit_price   │   │                      │
                  │    └──────────────┘   │                      │
                  │                        │                      │
                  │    ┌──────────────┐   │   ┌──────────────┐   │
                  │    │    Order     │   │   │  OrderItem   │   │
                  │    ├──────────────┤   │   ├──────────────┤   │
                  ├───►│ id           │   │   │ id           │   │
                  │    │ user_id (FK) │◄──┤   │ order_id(FK) │◄──┘
                  │    │ order_number │   │   │ product_id   │
                  │    │ status       │   │   │ quantity     │
                  │    │ total_amount │   │   │ unit_price   │
                  │    │ shipping_addr│───┘   └──────────────┘
                  │    └──────┬───────┘
                  │           │
                  │           ▼
                  │    ┌──────────────┐       ┌──────────────┐
                  │    │PaymentHistory│       │PaymentTxn    │
                  │    ├──────────────┤       ├──────────────┤
                  ├───►│ id           │──────►│ id           │
                       │ user_id (FK) │       │ payment_id   │
                       │ order_id (FK)│       │ action       │
                       │ amount       │       │ status       │
                       │ status       │       │ gateway_resp │
                       │ gateway_name │       └──────────────┘
                       └──────────────┘
```

### Key Tables Summary

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `User` | User accounts | username, email, phone, verification status |
| `Address` | User addresses | street, city, state, pin_code, is_default |
| `Cart` | Store-scoped shopping carts | user_id, store_id, coupon_code |
| `CartItem` | Items in cart | cart_id, product_id, quantity, price |
| `Order` | Customer orders | order_number, status, total_amount |
| `OrderItem` | Items in order | order_id, product_id, quantity |
| `PaymentHistory` | Payment records | transaction_id, amount, status, gateway |
| `JWTSession` | JWT session tracking | jti, device_type, expires_at |
| `ExpiringToken` | Legacy token auth | key, user_id, expiry |
| `SupportTicket` | Customer support | subject, status, priority |

### Indexing Strategy

- **User lookups**: Indexed on `username`, `email`, `phone_number`
- **Cart queries**: Composite index on `(user_id, store_id)`
- **Order searches**: Indexed on `order_number`, `status`, `order_date`
- **Payment lookups**: Indexed on `transaction_id`, `gateway_transaction_id`
- **Session management**: Indexed on `jti`, `expires_at`

---

## 🔒 Security Measures

### Multi-Layer Security Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Layer 1: Network Security                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ • HTTPS/TLS 1.3 encryption                               │    │
│  │ • WAF (Web Application Firewall)                         │    │
│  │ • DDoS protection                                        │    │
│  │ • IP whitelisting for admin endpoints                    │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  Layer 2: Application Security                                   │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ • Rate limiting (IP + User based)                        │    │
│  │ • CORS configuration                                     │    │
│  │ • CSRF protection                                        │    │
│  │ • Security headers (CSP, HSTS, X-Frame-Options)          │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  Layer 3: Authentication Security                                │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ • JWT with short-lived access tokens                     │    │
│  │ • Refresh token rotation                                 │    │
│  │ • Token blacklisting on logout                           │    │
│  │ • Device tracking and session management                 │    │
│  │ • Account lockout after failed attempts                  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  Layer 4: Data Security                                          │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ • Password hashing (PBKDF2/Argon2)                       │    │
│  │ • Token hashing before storage                           │    │
│  │ • Input validation and sanitization                      │    │
│  │ • SQL injection prevention (ORM)                         │    │
│  │ • Server-side price calculations                         │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  Layer 5: Payment Security                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ • PCI-DSS compliant payment handling                     │    │
│  │ • Checksum verification for callbacks                    │    │
│  │ • Server-side amount validation                          │    │
│  │ • Anti-replay protection                                 │    │
│  │ • Transaction verification with gateway                  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Rate Limiting Configuration

| Endpoint Category | Limit | Window |
|------------------|-------|--------|
| Anonymous requests | 50 | per minute |
| Authenticated requests | 200 | per minute |
| Login attempts | 3 | per minute |
| Registration | 5 | per hour |
| Payment operations | 10 | per hour |
| Password reset | 3 | per hour |

### Account Security Features

- **Brute Force Protection**: Account lockout after 5 failed login attempts
- **Lockout Duration**: 60 minutes (configurable)
- **IP-based Throttling**: Suspicious IPs are temporarily blocked
- **Session Management**: Users can view and terminate active sessions
- **Multi-device Support**: Track and manage sessions across devices

---

## 🚀 Deployment Pipeline

### CI/CD Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DEPLOYMENT PIPELINE                                  │
└─────────────────────────────────────────────────────────────────────────────┘

┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Developer  │     │   GitHub     │     │   CI/CD      │     │  Production  │
│   Workstation│────►│   Repository │────►│   Pipeline   │────►│   Server     │
└──────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
       │                    │                    │                    │
       │                    │                    │                    │
       ▼                    ▼                    ▼                    ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│ Local Dev    │     │ Branch       │     │ Automated    │     │ Gunicorn +   │
│ Environment  │     │ Protection   │     │ Testing      │     │ NGINX        │
│              │     │              │     │              │     │              │
│ • Django Dev │     │ • PR Reviews │     │ • Unit Tests │     │ • SSL/TLS    │
│ • SQLite     │     │ • Checks     │     │ • Lint       │     │ • Load Bal   │
│ • Debug Mode │     │ • CI Status  │     │ • Security   │     │ • Caching    │
└──────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
                                                │
                                                ▼
                                         ┌──────────────┐
                                         │   Staging    │
                                         │   Server     │
                                         │              │
                                         │ • Full Tests │
                                         │ • QA Review  │
                                         │ • Load Test  │
                                         └──────────────┘
```

### Environment Configuration

| Environment | Database | Debug | SSL | Cache |
|-------------|----------|-------|-----|-------|
| Development | SQLite | ON | OFF | Local Memory |
| Staging | PostgreSQL | OFF | ON | Redis |
| Production | PostgreSQL | OFF | ON | Redis |

### Deployment Checklist

- [ ] Run migrations
- [ ] Collect static files
- [ ] Update environment variables
- [ ] Restart application servers
- [ ] Clear cache
- [ ] Verify health endpoint
- [ ] Monitor error rates

---

## 🛠 Tech Stack

### Backend

| Technology | Purpose | Version |
|------------|---------|---------|
| **Python** | Programming Language | 3.10+ |
| **Django** | Web Framework | 4.x |
| **Django REST Framework** | API Framework | 3.x |
| **SimpleJWT** | JWT Authentication | 5.x |
| **PostgreSQL** | Primary Database | 15+ |
| **Redis** | Caching & Sessions | 7.x |
| **Gunicorn** | WSGI Server | 21.x |
| **WhiteNoise** | Static Files | 6.x |

### Infrastructure

| Technology | Purpose |
|------------|---------|
| **NGINX** | Reverse Proxy / Load Balancer |
| **Docker** | Containerization |
| **GitHub Actions** | CI/CD Pipeline |
| **Google Cloud Storage** | Media Storage |
| **Sentry** | Error Monitoring |

### Payment Integrations

| Gateway | Type | Status |
|---------|------|--------|
| **Paytm** | Payment Gateway | ✅ Integrated |
| **PhonePe** | UPI Gateway | ✅ Integrated |

### Security Tools

| Tool | Purpose |
|------|---------|
| **Django Defender** | Brute Force Protection |
| **CORS Headers** | Cross-Origin Security |
| **Django Security Middleware** | Security Headers |

---

## 📁 Project Structure

```
s2cart-api/
├── Customer_API/                 # Django Project Settings
│   ├── __init__.py
│   ├── settings.py              # Configuration (env-based)
│   ├── urls.py                  # Root URL routing
│   ├── middleware.py            # Custom middleware
│   ├── exceptions.py            # Custom exception handlers
│   └── wsgi.py                  # WSGI entry point
│
├── authentication/              # Main Application
│   ├── models.py               # Data models
│   ├── views.py                # API views
│   ├── serializers.py          # DRF serializers
│   ├── urls.py                 # URL patterns
│   ├── middleware.py           # Auth middleware
│   ├── security_middleware.py  # Security layers
│   ├── utils.py                # Helper functions
│   ├── email_validators.py     # Email validation
│   ├── paytm_utils.py          # Paytm integration
│   ├── phonepe_utils.py        # PhonePe integration
│   └── management/
│       └── commands/           # Custom Django commands
│
├── API-Documents/              # Documentation
│   ├── PRODUCTION_DEPLOYMENT_GUIDE.md
│   ├── SYSTEM_VALIDATION_REPORT.md
│   └── INTEGRATION_GUIDES/
│
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Container definition
├── docker-compose.yml          # Local development
├── gunicorn_config.py          # Gunicorn configuration
├── .env.template               # Environment template
└── manage.py                   # Django CLI
```

---

## 💻 Sample Code

### Sample Model Structure (Skeleton)

```python
# models.py - Simplified structure (not actual implementation)

from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    """Extended user model with additional fields"""
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, blank=True)
    is_verified = models.BooleanField(default=False)
    # ... additional fields
    
    class Meta:
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['phone_number']),
        ]


class Cart(models.Model):
    """Store-scoped shopping cart"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    store_id = models.CharField(max_length=100)
    store_name = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'store_id'],
                name='unique_user_store_cart'
            )
        ]


class Order(models.Model):
    """Customer order"""
    STATUS_CHOICES = [
        ('PLACED', 'Placed'),
        ('CONFIRMED', 'Confirmed'),
        ('SHIPPED', 'Shipped'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order_number = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
```

### Sample API View (Skeleton)

```python
# views.py - Simplified structure (not actual implementation)

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

class CartListCreateView(generics.ListCreateAPIView):
    """List user carts or create new cart"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        # Validate cart limit
        # Create cart for store
        # Return response
        pass


class PaymentInitiateView(generics.CreateAPIView):
    """Initiate payment for order"""
    permission_classes = [IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        # Validate order belongs to user
        # Validate payment amount server-side
        # Generate payment token
        # Return payment data
        pass
```

### Sample Dockerfile

```dockerfile
# Dockerfile - Template (no secrets)

FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Collect static files
RUN python manage.py collectstatic --noinput

# Run gunicorn
CMD ["gunicorn", "--config", "gunicorn_config.py", "Customer_API.wsgi:application"]
```

### Environment Template

```bash
# .env.template - Configuration template (no actual values)

# Django Settings
DJANGO_SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=your-domain.com

# Database
DB_ENGINE=django.db.backends.postgresql
DB_NAME=your_db_name
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_URL=redis://localhost:6379/0

# Email
EMAIL_HOST=smtp.your-provider.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@domain.com
EMAIL_HOST_PASSWORD=your-email-password

# Payment Gateways (obtain from gateway dashboard)
PAYTM_MERCHANT_ID=your-merchant-id
PAYTM_MERCHANT_KEY=your-merchant-key
PHONEPE_MERCHANT_ID=your-merchant-id
PHONEPE_SALT_KEY=your-salt-key
```

---

## 📞 Contact

For detailed architecture discussions or interview walkthroughs:

> *"The full system is in production, so the repository is private, but I can walk you through the complete architecture and trade-offs."*

---

## 📄 License

This architectural overview is provided for educational and portfolio purposes. The full implementation is proprietary.

---

**Built with ❤️ using Django REST Framework**
