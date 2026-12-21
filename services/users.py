from sqlalchemy.ext.asyncio import AsyncSession
from repositories import UserRepository
from fastapi import HTTPException, status

class UserService:
    def __init__(self, db: AsyncSession):
        self.repository = UserRepository(db)

    async def get_user_by_id(self, user_id: int):
        user = await self.repository.get_user_by_id(user_id)

        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
        return user

    
    async def delete_user(self, user_id: int):
        user = await self.repository.get_user_by_id(user_id)
        await self.repository.delete_user(user_id)

        return user