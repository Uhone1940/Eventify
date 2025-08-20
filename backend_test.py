#!/usr/bin/env python3
"""
Backend Authentication Testing Suite for Eventify
Tests all authentication endpoints and functionality
"""

import asyncio
import aiohttp
import json
import os
from datetime import datetime
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
ROOT_DIR = Path(__file__).parent / "frontend"
load_dotenv(ROOT_DIR / '.env')

# Get backend URL from frontend .env
BACKEND_URL = os.environ.get('REACT_APP_BACKEND_URL', 'http://localhost:8001')
BASE_URL = f"{BACKEND_URL}/api"

class AuthTestSuite:
    def __init__(self):
        self.session = None
        self.test_user_token = None
        self.test_results = {
            'passed': 0,
            'failed': 0,
            'errors': []
        }
        
    async def setup(self):
        """Setup test session"""
        self.session = aiohttp.ClientSession()
        
    async def cleanup(self):
        """Cleanup test session"""
        if self.session:
            await self.session.close()
            
    def log_result(self, test_name: str, success: bool, message: str = ""):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
        if message:
            print(f"   {message}")
        
        if success:
            self.test_results['passed'] += 1
        else:
            self.test_results['failed'] += 1
            self.test_results['errors'].append(f"{test_name}: {message}")
            
    async def test_user_registration(self):
        """Test user registration endpoint"""
        test_name = "User Registration API"
        
        try:
            # Test data
            user_data = {
                "name": "Demo User",
                "email": "demo@eventify.com",
                "password": "demo123"
            }
            
            async with self.session.post(
                f"{BASE_URL}/auth/register",
                json=user_data,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    # Verify response structure
                    if (data.get('success') and 
                        data.get('token') and 
                        data.get('user') and
                        data['user'].get('email') == user_data['email']):
                        
                        # Store token for later tests
                        self.test_user_token = data['token']
                        self.log_result(test_name, True, f"User registered successfully with token")
                        return True
                    else:
                        self.log_result(test_name, False, f"Invalid response structure: {data}")
                        return False
                        
                elif response.status == 409:
                    # User already exists - try login instead
                    self.log_result(test_name, True, "User already exists (expected for repeated tests)")
                    return await self.test_user_login()
                    
                else:
                    error_text = await response.text()
                    self.log_result(test_name, False, f"HTTP {response.status}: {error_text}")
                    return False
                    
        except Exception as e:
            self.log_result(test_name, False, f"Exception: {str(e)}")
            return False
            
    async def test_user_login(self):
        """Test user login endpoint"""
        test_name = "User Login API"
        
        try:
            login_data = {
                "email": "demo@eventify.com",
                "password": "demo123"
            }
            
            async with self.session.post(
                f"{BASE_URL}/auth/login",
                json=login_data,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    if (data.get('success') and 
                        data.get('token') and 
                        data.get('user')):
                        
                        self.test_user_token = data['token']
                        self.log_result(test_name, True, "Login successful with valid credentials")
                        return True
                    else:
                        self.log_result(test_name, False, f"Invalid response structure: {data}")
                        return False
                        
                else:
                    error_text = await response.text()
                    self.log_result(test_name, False, f"HTTP {response.status}: {error_text}")
                    return False
                    
        except Exception as e:
            self.log_result(test_name, False, f"Exception: {str(e)}")
            return False
            
    async def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        test_name = "Login with Invalid Credentials"
        
        try:
            login_data = {
                "email": "demo@eventify.com",
                "password": "wrongpassword"
            }
            
            async with self.session.post(
                f"{BASE_URL}/auth/login",
                json=login_data,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 401:
                    self.log_result(test_name, True, "Correctly rejected invalid credentials")
                    return True
                else:
                    error_text = await response.text()
                    self.log_result(test_name, False, f"Expected 401, got {response.status}: {error_text}")
                    return False
                    
        except Exception as e:
            self.log_result(test_name, False, f"Exception: {str(e)}")
            return False
            
    async def test_forgot_password(self):
        """Test forgot password endpoint"""
        test_name = "Forgot Password API"
        
        try:
            forgot_data = {
                "email": "demo@eventify.com"
            }
            
            async with self.session.post(
                f"{BASE_URL}/auth/forgot-password",
                json=forgot_data,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    if data.get('success'):
                        self.log_result(test_name, True, "Forgot password request processed")
                        return True
                    else:
                        self.log_result(test_name, False, f"Invalid response: {data}")
                        return False
                        
                else:
                    error_text = await response.text()
                    self.log_result(test_name, False, f"HTTP {response.status}: {error_text}")
                    return False
                    
        except Exception as e:
            self.log_result(test_name, False, f"Exception: {str(e)}")
            return False
            
    async def test_protected_route_with_token(self):
        """Test protected route with valid token"""
        test_name = "Protected Route with Valid Token"
        
        if not self.test_user_token:
            self.log_result(test_name, False, "No token available for testing")
            return False
            
        try:
            headers = {
                "Authorization": f"Bearer {self.test_user_token}",
                "Content-Type": "application/json"
            }
            
            async with self.session.get(
                f"{BASE_URL}/auth/me",
                headers=headers
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    if (data.get('email') == "demo@eventify.com" and 
                        data.get('name') == "Demo User"):
                        self.log_result(test_name, True, "Protected route accessible with valid token")
                        return True
                    else:
                        self.log_result(test_name, False, f"Invalid user data: {data}")
                        return False
                        
                else:
                    error_text = await response.text()
                    self.log_result(test_name, False, f"HTTP {response.status}: {error_text}")
                    return False
                    
        except Exception as e:
            self.log_result(test_name, False, f"Exception: {str(e)}")
            return False
            
    async def test_protected_route_without_token(self):
        """Test protected route without token"""
        test_name = "Protected Route without Token"
        
        try:
            async with self.session.get(
                f"{BASE_URL}/auth/me",
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 401:
                    self.log_result(test_name, True, "Correctly rejected request without token")
                    return True
                else:
                    error_text = await response.text()
                    self.log_result(test_name, False, f"Expected 401, got {response.status}: {error_text}")
                    return False
                    
        except Exception as e:
            self.log_result(test_name, False, f"Exception: {str(e)}")
            return False
            
    async def test_protected_route_invalid_token(self):
        """Test protected route with invalid token"""
        test_name = "Protected Route with Invalid Token"
        
        try:
            headers = {
                "Authorization": "Bearer invalid_token_here",
                "Content-Type": "application/json"
            }
            
            async with self.session.get(
                f"{BASE_URL}/auth/me",
                headers=headers
            ) as response:
                
                if response.status == 401:
                    self.log_result(test_name, True, "Correctly rejected invalid token")
                    return True
                else:
                    error_text = await response.text()
                    self.log_result(test_name, False, f"Expected 401, got {response.status}: {error_text}")
                    return False
                    
        except Exception as e:
            self.log_result(test_name, False, f"Exception: {str(e)}")
            return False
            
    async def test_password_strength_validation(self):
        """Test password strength validation"""
        test_name = "Password Strength Validation"
        
        try:
            # Test weak password
            weak_user_data = {
                "name": "Test User",
                "email": "test@example.com",
                "password": "123"  # Too short
            }
            
            async with self.session.post(
                f"{BASE_URL}/auth/register",
                json=weak_user_data,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 422:  # FastAPI returns 422 for validation errors
                    self.log_result(test_name, True, "Correctly rejected weak password")
                    return True
                else:
                    error_text = await response.text()
                    self.log_result(test_name, False, f"Expected 400, got {response.status}: {error_text}")
                    return False
                    
        except Exception as e:
            self.log_result(test_name, False, f"Exception: {str(e)}")
            return False
            
    async def run_all_tests(self):
        """Run all authentication tests"""
        print(f"🚀 Starting Backend Authentication Tests")
        print(f"📍 Backend URL: {BACKEND_URL}")
        print(f"📍 API Base URL: {BASE_URL}")
        print("=" * 60)
        
        await self.setup()
        
        try:
            # Test sequence
            await self.test_user_registration()
            await self.test_user_login()
            await self.test_login_invalid_credentials()
            await self.test_forgot_password()
            await self.test_protected_route_with_token()
            await self.test_protected_route_without_token()
            await self.test_protected_route_invalid_token()
            await self.test_password_strength_validation()
            
        finally:
            await self.cleanup()
            
        # Print summary
        print("=" * 60)
        print(f"📊 Test Results Summary:")
        print(f"✅ Passed: {self.test_results['passed']}")
        print(f"❌ Failed: {self.test_results['failed']}")
        
        if self.test_results['errors']:
            print(f"\n🔍 Failed Tests:")
            for error in self.test_results['errors']:
                print(f"   • {error}")
                
        return self.test_results['failed'] == 0

async def main():
    """Main test runner"""
    test_suite = AuthTestSuite()
    success = await test_suite.run_all_tests()
    
    if success:
        print(f"\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n💥 Some tests failed!")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)