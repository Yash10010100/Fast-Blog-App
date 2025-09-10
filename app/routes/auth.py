from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from ..database import get_db, serialize_id
from ..utils.auth import hash_password, verify_password, create_access_token, decode_access_token
from ..utils.ApiResponse import create_response, ApiResponse
from datetime import datetime, timezone

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

@router.post("/register")
async def register(username: str, email: str, password: str):
    user = await get_db()["users"].find_one({"email": email})
    if user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = await get_db()["users"].find_one({"username": username})
    if user:
        raise HTTPException(status_code=400, detail="Username already registered")

    new_user = {
        "username": username,
        "email": email,
        "password": hash_password(password),
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    }

    result = await get_db()["users"].insert_one(new_user)

    new_user=await get_db()["users"].find_one({"_id": result.inserted_id})

    return ApiResponse(200, "User created successfully", serialize_id(new_user))

# Login user
@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = await get_db()["users"].find_one({"username": form_data.username})
    if not user or not verify_password(form_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    tokens = await create_access_token({"sub": str(user["_id"])})

    res = JSONResponse(
        {
            "access_token": tokens["access_token"], "refresh_token": tokens["refresh_token"]
        },
        200
    )

    res.set_cookie(
        key="access_token",
        value=tokens["access_token"],
        httponly=True,
        samesite="strict",
        secure=False,
        max_age=24*60*60
    )

    res.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        httponly=True,
        samesite="strict",
        secure=False,
        max_age=10*24*60*60
    )

    return res

@router.post("/logout")
async def logout():
    res = JSONResponse(
        status_code=200,
        content='Logged out'
    )

    res.delete_cookie(
        key="access_token",
        httponly=True,
        samesite="strict"
    )

    res.delete_cookie(
        key="refresh_token",
        httponly=True,
        samesite="strict",
    )

    return res