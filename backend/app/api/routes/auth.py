from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordRequestForm

from backend.app.database.db import get_db
from backend.app.services.auth_service import AuthService
from backend.app.schemas.user_schema import UserCreate, UserResponse, TokenResponse
from backend.app.schemas.auth_schema import AuthResponse


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user"""
    auth_service = AuthService(db)
    user = await auth_service.register(
        username=user_data.username,
        password=user_data.password,
        email=user_data.email,
        role_id=user_data.role_id
    )
    return AuthResponse(
        message="User registered successfully",
        user_id=user.id
    )


@router.post("/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    """Login and get access token"""
    auth_service = AuthService(db)
    result = await auth_service.login(form_data.username, form_data.password)
    return result
