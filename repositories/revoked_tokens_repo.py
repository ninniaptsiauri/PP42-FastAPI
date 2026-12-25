from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from sqlalchemy import insert, select
from models import RevokedToken

class RevokedTokenRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_revoked_token(self, jti: str, expired_at: datetime):
        stmt = insert(RevokedToken).values(jti=jti, expired_at=expired_at)

        await self.db.execute(stmt)
        await self.db.commit()

    async def exists_by_jti(self, jti: str):
        token_id = await self.db.scalar(select(RevokedToken.id).where(RevokedToken.jti == jti))

        return token_id is not None

    