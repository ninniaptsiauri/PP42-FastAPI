from fastapi import APIRouter, Depends, status
from schemas import UserRegisterSchema, UserResponseSchema, LoginSchema, TokenPair, RefreshToken
from sqlalchemy.ext.asyncio import AsyncSession
from core import get_db, get_current_user, required_role
from services import AuthService
from models import User, UserRole



router = APIRouter(prefix="/auth", tags=['auth'])


@router.post("/register", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
async def register_user(data: UserRegisterSchema, db: AsyncSession = Depends(get_db)):
    auth_service = AuthService(db)

    user = await auth_service.register(data) 

    return user


@router.post("/login", response_model=TokenPair)
async def login(data: LoginSchema, db: AsyncSession = Depends(get_db)):
    auth_service = AuthService(db)

    token = await auth_service.login(data)
    return token


@router.post("/refresh_token")
async def refresh_token(data: RefreshToken, db: AsyncSession = Depends(get_db)):
    auth_service = AuthService(db)

    return await auth_service.refresh_token(data.refresh_token)


@router.get('/me', response_model=UserResponseSchema)
async def me(current_user: User = Depends(required_role(UserRole.admin, UserRole.customer))):
    return current_user


@router.post('/logout')
async def logout(data: RefreshToken, db: AsyncSession = Depends(get_db)):
    auth_service = AuthService(db)

    await auth_service.logout(data.refresh_token)

    return {'message': 'You logged out'}