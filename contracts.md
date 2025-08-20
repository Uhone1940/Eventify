# Eventify Authentication Backend - API Contracts & Integration Plan

## Overview
This document defines the API contracts and integration plan for implementing real backend authentication to replace the mock data system.

## Current Mock Data (to be replaced)
- `mockLogin()` in `/app/frontend/src/services/mock.js`
- localStorage-based session management
- Demo credentials: demo@eventify.com / demo123

## API Contracts

### 1. User Authentication Endpoints

#### POST /api/auth/login
**Request:**
```json
{
  "email": "user@example.com",
  "password": "plaintext_password"
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Login successful",
  "user": {
    "id": "user_id",
    "email": "user@example.com",
    "name": "User Name",
    "created_at": "2025-01-20T10:00:00Z"
  },
  "token": "jwt_token_here"
}
```

**Response (Error):**
```json
{
  "success": false,
  "message": "Invalid email or password"
}
```

#### POST /api/auth/register
**Request:**
```json
{
  "name": "Full Name",
  "email": "user@example.com",
  "password": "plaintext_password"
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "User registered successfully",
  "user": {
    "id": "user_id",
    "email": "user@example.com",
    "name": "Full Name",
    "created_at": "2025-01-20T10:00:00Z"
  },
  "token": "jwt_token_here"
}
```

#### POST /api/auth/forgot-password
**Request:**
```json
{
  "email": "user@example.com"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Password reset instructions sent to your email"
}
```

#### GET /api/auth/me (Protected Route)
**Headers:**
```
Authorization: Bearer jwt_token_here
```

**Response:**
```json
{
  "success": true,
  "user": {
    "id": "user_id",
    "email": "user@example.com",
    "name": "Full Name",
    "created_at": "2025-01-20T10:00:00Z"
  }
}
```

## Database Schema

### User Model (MongoDB)
```python
{
  "_id": ObjectId,
  "name": "string",
  "email": "string (unique)",
  "password_hash": "string (bcrypt hashed)",
  "created_at": datetime,
  "updated_at": datetime,
  "is_verified": boolean,
  "last_login": datetime
}
```

## Backend Implementation Plan

### 1. Dependencies to Add
- `python-jose[cryptography]` - JWT token handling
- `passlib[bcrypt]` - Password hashing
- `python-multipart` - Form data handling

### 2. Core Components to Implement
- **User Model** (`/app/backend/models/user.py`)
- **Authentication Service** (`/app/backend/services/auth.py`)
- **Auth Routes** (`/app/backend/routes/auth.py`)
- **JWT Middleware** (`/app/backend/middleware/auth.py`)
- **Password utilities** (`/app/backend/utils/password.py`)

### 3. Security Features
- Password hashing with bcrypt (12 rounds)
- JWT tokens with 24-hour expiration
- Email validation
- Rate limiting for auth endpoints
- Secure password requirements

## Frontend Integration Plan

### 1. Files to Update
- Replace `/app/frontend/src/services/mock.js` with `/app/frontend/src/services/auth.js`
- Update `LoginPage.jsx` to use real API endpoints
- Add axios interceptors for JWT token handling
- Implement proper error handling

### 2. Authentication Flow
1. User submits login form
2. Frontend calls `/api/auth/login`
3. Backend validates credentials and returns JWT
4. Frontend stores JWT in localStorage
5. All subsequent API calls include JWT in Authorization header
6. Frontend redirects to dashboard on successful login

### 3. Token Management
- Store JWT in localStorage as `eventify_token`
- Add Authorization header: `Bearer {token}`
- Handle token expiration and refresh logic
- Clear token on logout

## Error Handling Strategy

### Backend Errors
- 400: Bad Request (validation errors)
- 401: Unauthorized (invalid credentials)
- 403: Forbidden (insufficient permissions)  
- 409: Conflict (email already exists)
- 500: Internal Server Error

### Frontend Error Handling
- Network errors: Show connection error message
- 401 responses: Redirect to login page
- Validation errors: Show field-specific errors
- Generic errors: Show toast notifications

## Demo Data Setup
After implementation, create demo user:
- Name: "Demo User"
- Email: "demo@eventify.com" 
- Password: "demo123"

## Testing Checklist
- [ ] User registration with validation
- [ ] User login with correct credentials
- [ ] User login with incorrect credentials
- [ ] Password hashing verification
- [ ] JWT token generation and validation
- [ ] Protected route access with valid token
- [ ] Protected route access with invalid token
- [ ] Forgot password flow
- [ ] Frontend-backend integration
- [ ] Error handling for all scenarios