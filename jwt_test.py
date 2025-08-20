#!/usr/bin/env python3
"""
Additional JWT and Password Security Tests
"""

import sys
import os
sys.path.append('/app/backend')

from utils.jwt import create_access_token, verify_token, get_user_id_from_token
from utils.password import hash_password, verify_password, is_strong_password
from datetime import datetime, timedelta

def test_jwt_functionality():
    """Test JWT token creation and verification"""
    print("🔐 Testing JWT Token Management...")
    
    # Test token creation
    test_data = {"user_id": "test-123", "email": "test@example.com"}
    token = create_access_token(test_data)
    
    if token:
        print("✅ JWT token creation: PASS")
    else:
        print("❌ JWT token creation: FAIL")
        return False
    
    # Test token verification
    payload = verify_token(token)
    if payload and payload.get("user_id") == "test-123":
        print("✅ JWT token verification: PASS")
    else:
        print("❌ JWT token verification: FAIL")
        return False
    
    # Test user ID extraction
    user_id = get_user_id_from_token(token)
    if user_id == "test-123":
        print("✅ JWT user ID extraction: PASS")
    else:
        print("❌ JWT user ID extraction: FAIL")
        return False
    
    # Test invalid token
    invalid_payload = verify_token("invalid_token")
    if invalid_payload is None:
        print("✅ JWT invalid token handling: PASS")
    else:
        print("❌ JWT invalid token handling: FAIL")
        return False
    
    return True

def test_password_functionality():
    """Test password hashing and verification"""
    print("\n🔒 Testing Password Security...")
    
    test_password = "demo123"
    
    # Test password hashing
    hashed = hash_password(test_password)
    if hashed and hashed != test_password:
        print("✅ Password hashing: PASS")
    else:
        print("❌ Password hashing: FAIL")
        return False
    
    # Test password verification
    if verify_password(test_password, hashed):
        print("✅ Password verification (correct): PASS")
    else:
        print("❌ Password verification (correct): FAIL")
        return False
    
    # Test wrong password
    if not verify_password("wrongpassword", hashed):
        print("✅ Password verification (incorrect): PASS")
    else:
        print("❌ Password verification (incorrect): FAIL")
        return False
    
    # Test password strength validation
    valid, msg = is_strong_password("demo123")
    if valid:
        print("✅ Password strength (valid): PASS")
    else:
        print(f"❌ Password strength (valid): FAIL - {msg}")
        return False
    
    # Test weak password
    valid, msg = is_strong_password("123")
    if not valid and "at least 6 characters" in msg:
        print("✅ Password strength (weak): PASS")
    else:
        print(f"❌ Password strength (weak): FAIL - {msg}")
        return False
    
    return True

def main():
    """Run all utility tests"""
    print("🧪 Running Backend Utility Tests")
    print("=" * 50)
    
    jwt_success = test_jwt_functionality()
    password_success = test_password_functionality()
    
    print("\n" + "=" * 50)
    if jwt_success and password_success:
        print("🎉 All utility tests passed!")
        return 0
    else:
        print("💥 Some utility tests failed!")
        return 1

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)