from sqlalchemy.ext.asyncio import AsyncSession
from repositories import UserRepository
from schemas import UserRegisterSchema
from fastapi import HTTPException, status
from core import hash_password


class AuthService:
    def __init__(self, db: AsyncSession):
        self.repository = UserRepository(db)

    async def register(self, user: UserRegisterSchema):
        existing = await self.repository.get_user_by_email(user.email)

        if existing is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Email already exists')
        
        hashed_password = hash_password(user.password)

        user = await self.repository.create_user(name=user.name, email=user.email, hash_password=hashed_password)

        return user