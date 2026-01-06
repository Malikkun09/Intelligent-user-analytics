from pydantic import BaseModel
from typing import Optional


class TokenPayload(BaseModel):
    sub: int
    username: str
    role: str
    exp: Optional[int] = None


class AuthResponse(BaseModel):
    message: str
    user_id: Optional[int] = None
