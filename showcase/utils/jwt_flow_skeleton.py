"""
S2Cart - JWT Flow Skeleton
===========================

This is a simplified skeleton demonstrating the JWT authentication flow.
Actual security implementations and validations are not included.

For interview discussions, this demonstrates:
- JWT token structure
- Session tracking pattern
- Device-aware authentication
- Token refresh mechanism
"""

from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.response import Response
from rest_framework import status


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT serializer with additional claims.
    
    Token Structure:
    {
        "access": "eyJ...",   # Short-lived access token (7 days default)
        "refresh": "eyJ...",  # Long-lived refresh token (30 days default)
        "user": {...},        # User data
        "device_type": "ANDROID",
        "device_id": "unique_device_id"
    }
    
    Access Token Payload:
    {
        "token_type": "access",
        "exp": 1234567890,
        "jti": "unique_jwt_id",
        "user_id": 1,
        "username": "john_doe",
        "email": "john@example.com"
    }
    """
    
    @classmethod
    def get_token(cls, user):
        """Generate token with custom claims"""
        # token = super().get_token(user)
        # 
        # # Add custom claims
        # token['username'] = user.username
        # token['email'] = user.email
        # token['is_verified'] = user.is_verified
        # 
        # return token
        pass


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Custom JWT login view with session tracking.
    
    POST /api/token/
    
    Request:
    {
        "username": "john_doe",  # or "email": "john@example.com"
        "password": "secure_password",
        "device_type": "ANDROID",  # ANDROID, WEB, IOS, API
        "device_id": "unique_device_identifier"
    }
    
    Response:
    {
        "access": "eyJ...",
        "refresh": "eyJ...",
        "user": {
            "id": 1,
            "username": "john_doe",
            "email": "john@example.com",
            ...
        },
        "device_type": "ANDROID"
    }
    
    Security Checks:
    1. Validate credentials
    2. Check account lock status
    3. Check email verification status
    4. Track failed login attempts
    5. Create session record
    """
    serializer_class = CustomTokenObtainPairSerializer
    
    def post(self, request, *args, **kwargs):
        """
        JWT login with enhanced security.
        """
        # serializer = self.get_serializer(data=request.data)
        # 
        # try:
        #     serializer.is_valid(raise_exception=True)
        #     user = serializer.user
        #     
        #     # Check account lock
        #     if user.is_locked:
        #         return Response({'error': 'Account locked'}, status=403)
        #     
        #     # Check verification
        #     if not user.is_verified:
        #         return Response({'error': 'Email not verified'}, status=403)
        #     
        #     # Get device info
        #     device_type = request.data.get('device_type', 'API')
        #     device_id = request.data.get('device_id')
        #     
        #     # Create JWT session record
        #     create_jwt_session(user, jti, device_type, device_id, ...)
        #     
        #     # Return tokens with user data
        #     response_data = serializer.validated_data
        #     response_data['user'] = UserSerializer(user).data
        #     
        #     return Response(response_data)
        #     
        # except Exception:
        #     # Track failed login
        #     user.failed_login_attempts += 1
        #     if user.failed_login_attempts >= 5:
        #         user.lock_account()
        pass


class CustomTokenRefreshView(TokenRefreshView):
    """
    JWT token refresh view.
    
    POST /api/token/refresh/
    
    Request:
    {
        "refresh": "eyJ..."
    }
    
    Response:
    {
        "access": "eyJ...",
        "refresh": "eyJ..."  # Rotated refresh token
    }
    
    Features:
    - Refresh token rotation
    - Old token blacklisting
    - Session extension
    """
    
    def post(self, request, *args, **kwargs):
        """Refresh access token"""
        # response = super().post(request, *args, **kwargs)
        # 
        # # Log token refresh
        # logger.info(f"Token refreshed for user")
        # 
        # return response
        pass


class JWTLogoutView(APIView):
    """
    JWT logout with token blacklisting.
    
    POST /api/token/logout/
    
    Request:
    {
        "refresh": "eyJ...",
        "logout_type": "current"  # current, all, device_type
    }
    
    Actions:
    - current: Blacklist current token only
    - all: Blacklist all user tokens, terminate all sessions
    - device_type: Blacklist tokens for specific device type
    """
    
    def post(self, request):
        """
        Logout and blacklist tokens.
        """
        # refresh_token = request.data.get("refresh")
        # logout_type = request.data.get('logout_type', 'current')
        # 
        # if logout_type == 'all':
        #     # Terminate all sessions
        #     JWTSession.objects.filter(user=request.user).update(is_active=False)
        #     # Blacklist token
        #     RefreshToken(refresh_token).blacklist()
        #     
        # elif logout_type == 'current':
        #     # Blacklist current token only
        #     RefreshToken(refresh_token).blacklist()
        pass


"""
JWT Session Tracking
====================

The system maintains session records for each JWT token issued.

JWTSession Model:
- user: Reference to user
- jti: JWT ID (unique identifier from token)
- device_type: ANDROID, WEB, IOS, API
- device_id: Unique device identifier
- ip_address: IP address at login
- user_agent: Browser/app user agent
- created_at: Session creation time
- last_activity: Last API call timestamp
- expires_at: Token expiration time
- is_active: Session status

Benefits:
1. See all active sessions
2. Remote logout capability
3. Suspicious activity detection
4. Analytics on device usage
"""


"""
Token Configuration (settings.py)
=================================

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=7),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=30),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    
    'JTI_CLAIM': 'jti',
}
"""


"""
Usage in Client (Android/iOS)
=============================

// Login
POST /api/token/
Body: {"email": "user@example.com", "password": "...", "device_type": "ANDROID"}
Store: access_token, refresh_token

// API Calls
GET /api/auth/profile/
Headers: Authorization: Bearer <access_token>

// Token Refresh (when access token expires)
POST /api/token/refresh/
Body: {"refresh": <refresh_token>}
Update: access_token, refresh_token

// Logout
POST /api/token/logout/
Body: {"refresh": <refresh_token>}
Clear: local tokens
"""
