from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta
from core import settings
import uuid

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

def hash_password(plain_password: str) -> str:
    return pwd_context.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()

    current_time = datetime.utcnow()
    access_token_lifetime = timedelta(minutes=settings.access_token_expire_minutes) 
    expire_time = current_time + access_token_lifetime

    to_encode.update({'exp': expire_time, 'type': 'access', 'jti': str(uuid.uuid4())})

    jwt_obj = jwt.encode(to_encode, settings.secret, algorithm=settings.algorithm)

    # print(jwt_obj)
    return jwt_obj


def create_refresh_token(data: dict):
    to_encode = data.copy()
    current_time = datetime.utcnow()
    expire_time = current_time + timedelta(days=settings.refresh_token_expire_days)

    to_encode.update({'exp': expire_time, 'type': 'refresh', 'jti': str(uuid.uuid4())})
    return jwt.encode(to_encode, settings.secret, algorithm=settings.algorithm) 


def decode_token(token: str):
    return jwt.decode(token, settings.secret, algorithms=[settings.algorithm])