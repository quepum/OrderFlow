from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.enums import UserRole


class RegisterRequest(BaseModel):
    """Payload for courier registration."""
    email: EmailStr
    password: str = Field(min_length=8)

class UserResponse(BaseModel):
    """Public user representation."""
    id: int
    email: EmailStr
    role: UserRole
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    """JWT access token response."""
    access_token: str
    token_type: str = "bearer"
