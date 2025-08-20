from fastapi import APIRouter, HTTPException, status, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from ..database import get_database
from ..models.user import UserCreate, UserLogin, UserResponse, LoginResponse, ForgotPasswordRequest, ApiResponse
from ..utils.password import hash_password, verify_password, is_strong_password
from ..utils.jwt import create_access_token
from ..middleware.auth import get_current_user
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["authentication"])

@router.post("/register", response_model=LoginResponse)
async def register_user(
    user_data: UserCreate,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Register a new user"""
    try:
        # Validate password strength
        is_valid, error_msg = is_strong_password(user_data.password)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )
        
        # Check if user already exists
        existing_user = await db.users.find_one({"email": user_data.email})
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email already exists"
            )
        
        # Hash password and create user
        password_hash = hash_password(user_data.password)
        
        from ..models.user import User
        new_user = User(
            name=user_data.name,
            email=user_data.email,
            password_hash=password_hash,
            is_verified=True  # For demo purposes, auto-verify
        )
        
        # Insert user into database
        user_dict = new_user.dict()
        await db.users.insert_one(user_dict)
        
        # Create access token
        access_token = create_access_token(data={"user_id": new_user.id, "email": new_user.email})
        
        # Update last login
        await db.users.update_one(
            {"id": new_user.id},
            {"$set": {"last_login": datetime.utcnow()}}
        )
        
        user_response = UserResponse(
            id=new_user.id,
            name=new_user.name,
            email=new_user.email,
            created_at=new_user.created_at,
            is_verified=new_user.is_verified,
            last_login=datetime.utcnow()
        )
        
        return LoginResponse(
            success=True,
            message="User registered successfully",
            user=user_response,
            token=access_token
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during registration"
        )

@router.post("/login", response_model=LoginResponse)
async def login_user(
    login_data: UserLogin,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Authenticate user and return JWT token"""
    try:
        # Find user by email
        user_data = await db.users.find_one({"email": login_data.email})
        if not user_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Verify password
        if not verify_password(login_data.password, user_data["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Update last login
        await db.users.update_one(
            {"id": user_data["id"]},
            {"$set": {"last_login": datetime.utcnow()}}
        )
        
        # Create access token
        access_token = create_access_token(data={"user_id": user_data["id"], "email": user_data["email"]})
        
        user_response = UserResponse(
            id=user_data["id"],
            name=user_data["name"],
            email=user_data["email"],
            created_at=user_data["created_at"],
            is_verified=user_data["is_verified"],
            last_login=datetime.utcnow()
        )
        
        return LoginResponse(
            success=True,
            message="Login successful",
            user=user_response,
            token=access_token
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during login"
        )

@router.post("/forgot-password", response_model=ApiResponse)
async def forgot_password(
    request: ForgotPasswordRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Send password reset instructions (mock implementation)"""
    try:
        # Check if user exists
        user = await db.users.find_one({"email": request.email})
        
        # Always return success to prevent email enumeration
        # In production, you would send an actual email here
        return ApiResponse(
            success=True,
            message="If an account with that email exists, password reset instructions have been sent"
        )
        
    except Exception as e:
        logger.error(f"Forgot password error: {str(e)}")
        return ApiResponse(
            success=True,
            message="If an account with that email exists, password reset instructions have been sent"
        )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: UserResponse = Depends(get_current_user)
):
    """Get current authenticated user information"""
    return current_user

@router.post("/logout", response_model=ApiResponse)
async def logout_user():
    """Logout user (client-side token removal)"""
    return ApiResponse(
        success=True,
        message="Logged out successfully"
    )