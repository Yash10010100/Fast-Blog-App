from fastapi import FastAPI
from fastapi.responses import JSONResponse
from .routes import auth, blog
from app.database import connect_db, close_db, get_db
from contextlib import asynccontextmanager
from .utils.ApiResponse import create_response, ApiResponse
import json

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()

app = FastAPI(title="FastAPI Blog App", lifespan=lifespan)

# Register routes
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(blog.router, prefix="/blogs", tags=["Blogs"])

@app.get("/")
async def root():
    print(get_db())
    res=JSONResponse(create_response(200, "Everything fine", {}), 200)
    res.set_cookie("access_token","nothing")
    return ApiResponse(200, "Everything fine", {})
