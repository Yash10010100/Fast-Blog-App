from pydantic import BaseModel, EmailStr
from typing import Optional

class User(BaseModel):
    username: str
    email: EmailStr
    password: str   # hashed password
    refreshtoken: Optional[str] = None
