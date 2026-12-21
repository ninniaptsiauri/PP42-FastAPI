from fastapi import APIRouter, Depends, status
from schemas import UserRegisterSchema, UserResponseSchema
from sqlalchemy.ext.asyncio import AsyncSession
from core import get_db
from services import AuthService



router = APIRouter(prefix="/auth", tags=['auth'])


@router.post("/register", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
async def register_user(data: UserRegisterSchema, db: AsyncSession = Depends(get_db)):
    auth_service = AuthService(db)

    user = await auth_service.register(data) 

    return user