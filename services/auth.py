from sqlalchemy.ext.asyncio import AsyncSession
from repositories import UserRepository, RevokedTokenRepository
from schemas import UserRegisterSchema, LoginSchema, TokenPair
from fastapi import HTTPException, status
from core import hash_password, verify_password, create_access_token, decode_token, create_refresh_token
from jose import JWTError
from datetime import datetime, timezone


class AuthService:
    def __init__(self, db: AsyncSession):
        self.repository = UserRepository(db)
        self.revoked_repo = RevokedTokenRepository(db)

    async def register(self, user: UserRegisterSchema):
        existing = await self.repository.get_user_by_email(user.email)

        if existing is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Email already exists')
        
        hashed_password = hash_password(user.password)

        user = await self.repository.create_user(name=user.name, email=user.email, hash_password=hashed_password)

        return user


    async def login(self, data: LoginSchema):
        user = await self.repository.get_user_by_email(data.email)

        hashed_password = user.hash_password
        plain_password = data.password

        password_ok = verify_password(plain_password, hashed_password)

        if user is None or not password_ok or not user.is_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')

        token = await self._issue_token(user)
        return token


    async def logout(self, token: str):
        try:
            payload = decode_token(token)
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

        if payload.get('type') != 'refresh':
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Wrong token type")

        jti = payload.get('jti')
        exp = payload.get('exp')

        if jti is not None and exp is not None:
            expired_at = datetime.fromtimestamp(exp, tz=timezone.utc)
            await self.revoked_repo.create_revoked_token(jti=jti, expired_at=expired_at)


    async def refresh_token(self, refresh_token: str):
        try:
            payload = decode_token(refresh_token)
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid refresh token')

        if payload.get('type') != 'refresh':
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Wrong token type")

        jti = payload.get("jti")
        if jti is not None and await self.revoked_repo.exists_by_jti(jti):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has been revoked")


        user = await self.repository.get_user_by_id(int(payload['sub']))
        if user is None or not user.is_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User no longer active")

        return await self._issue_token(user)


    async def _issue_token(self, user):
        token_data = {'sub': str(user.id), 'name': user.name, 'email': user.email, 'is_active': user.is_active}
        refresh_data = {"sub": str(user.id)}

        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(refresh_data)

        return TokenPair(access_token=access_token, refresh_token=refresh_token)

 