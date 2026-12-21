from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from sqlalchemy import select
from models import User
from schemas import UserCreateSchema
from repositories import UserRepository
from services import UserService

router = APIRouter(prefix='/products', tags=['products'])

@router.get('')
async def get_users(db: AsyncSession = Depends(get_db)):
    user_repo = UserRepository(db)
    users = await user_repo.get_all_users()

    return {'message': 'get users'}


@router.get('/{user_id}')
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user_serv = UserService(db)
    user = await user_serv.get_user_by_id(user_id)

    return {'message': 'get user'}


@router.post('')
async def create_user(user: UserCreateSchema, db: AsyncSession = Depends(get_db)):
    user_repo = UserRepository(db)
    user = await user_repo.create_user(user.name, user.email)

    return {'message': 'user created'}


@router.delete('/{user_id}')
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user_serv = UserService(db)
    user = await user_serv.delete_user(user_id)

    return {'message': 'user deleted'}