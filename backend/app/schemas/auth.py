from pydantic import BaseModel, Field, ConfigDict
from pydantic import EmailStr


class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    phone: str | None = Field(default=None, max_length=15)


class UserLogin(BaseModel):
    email: EmailStr
    password: str



from uuid import UUID

class UserResponse(BaseModel):
    id: UUID
    full_name: str
    email: str
    phone: str | None
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)



class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"