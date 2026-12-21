from pydantic import BaseModel, EmailStr

class UserRegisterSchema(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserResponseSchema(BaseModel):
    name: str
    email: str
    is_active: bool