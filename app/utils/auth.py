from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from ..config import settings
from fastapi import Depends, HTTPException, Request, status
from ..database import get_db, serialize_id
from bson import ObjectId

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

access_token_secret = settings.ACCESS_TOKEN_SECRET
refresh_token_secret = settings.ACCESS_TOKEN_SECRET

# Password hashing
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)

# JWT utils
async def create_access_token(data: dict, expires_delta: int = None):
    access_encode = data.copy()
    access_expire = datetime.now(timezone.utc) + timedelta(minutes=expires_delta or settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_encode.update({"exp": access_expire})

    refresh_encode = data.copy()
    refresh_expire = datetime.now(timezone.utc) + timedelta(minutes=expires_delta or settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    refresh_encode.update({"exp": refresh_expire})

    access_token=jwt.encode(access_encode, settings.ACCESS_TOKEN_SECRET, algorithm=settings.ALGORITHM)

    refresh_token=jwt.encode(refresh_encode, settings.REFRESH_TOKEN_SECRET, algorithm=settings.ALGORITHM)

    user = await get_db()["users"].update_one({"_id": ObjectId(data["sub"])}, {"$set":{"refreshtoken": refresh_token}})

    return {
        "access_token":access_token,
        "refresh_token":refresh_token
    }

def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, settings.ACCESS_TOKEN_SECRET, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Get current user
async def get_current_user(req: Request):
    access_token = req.cookies.get("access_token")

    if not access_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No tokens")
    
    payload = decode_access_token(access_token)

    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user = await get_db()["users"].find_one({"_id": ObjectId(payload["sub"])})

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return serialize_id(user)