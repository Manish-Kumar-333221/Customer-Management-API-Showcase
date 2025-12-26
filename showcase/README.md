# S2Cart Showcase - Sample Code

This directory contains **skeleton code** demonstrating the architecture and patterns used in the S2Cart e-commerce API.

## ⚠️ Important Notice

This is **NOT** the production codebase. It contains:
- ✅ Model structures (with dummy fields)
- ✅ API endpoint patterns
- ✅ JWT flow documentation
- ✅ Dockerfile template
- ✅ Environment configuration template

It does **NOT** contain:
- ❌ Actual business logic
- ❌ Security implementations
- ❌ Payment gateway integrations
- ❌ Real credentials or secrets
- ❌ Proprietary algorithms

## Directory Structure

```
showcase/
├── README.md                    # This file
├── models/
│   ├── user_model_skeleton.py   # User model structure
│   ├── cart_model_skeleton.py   # Multi-store cart architecture
│   └── payment_model_skeleton.py # Payment processing models
├── views/
│   └── api_views_skeleton.py    # API view patterns
├── utils/
│   └── jwt_flow_skeleton.py     # JWT authentication flow
├── Dockerfile.template          # Container configuration
└── env.template                 # Environment variables template
```

## How to Use This

### For Interviews
Use these files to discuss:
1. **Architecture decisions** - Why certain patterns were chosen
2. **Trade-offs** - Performance vs. complexity considerations
3. **Scalability** - How the system handles growth
4. **Security** - Multi-layer security approach

### For Portfolio
These files demonstrate:
1. **Production-style code** - Clean, documented, maintainable
2. **Modern patterns** - DRF, JWT, multi-tenancy
3. **Security awareness** - Rate limiting, input validation
4. **API design** - RESTful endpoints, proper status codes

## Key Talking Points

### Multi-Store Cart Architecture
- Each user can have up to 5 carts (configurable)
- Carts are scoped by store_id
- Independent checkout per store
- Store-specific coupon support

### Payment Processing
- Multi-gateway support (Paytm, PhonePe)
- Server-side amount calculation (never trust client)
- Comprehensive audit logging
- Retry mechanism for failed payments

### Session Management
- Device tracking across Android/iOS/Web
- Remote session termination
- JWT with refresh token rotation
- Token blacklisting on logout

## Full Implementation

> The full implementation is private due to production deployment. 
> For detailed architecture discussions or code reviews, please contact me directly.
