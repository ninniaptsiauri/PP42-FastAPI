from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from core import get_db, decode_token
from jose import JWTError
from services import UserService
from models import UserRole, User


bearer_schema = HTTPBearer()

credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                            detail="Invalid Credentials", headers={"WWW-Authenticate": "Bearer"})


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_schema), 
                           db: AsyncSession = Depends(get_db)):
    token = credentials.credentials

    try:
        payload = decode_token(token)
    except JWTError:
        raise credentials_exception

    if payload.get('type') != 'access':
        raise credentials_exception

    user_id = payload.get('sub')
    if not user_id:
        raise credentials_exception

    user_service = UserService(db)
    user = await user_service.get_user_by_id(int(user_id))

    if user is None or not user.is_active:
        raise credentials_exception

    return user 


def required_role(*allowed_roles: UserRole):
    async def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You don't have required role")

        return current_user

    return role_checker