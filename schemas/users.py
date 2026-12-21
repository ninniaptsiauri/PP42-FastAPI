from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional

class UserCreateSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    name: str = Field(max_length=50)
    email: Optional[EmailStr] = None