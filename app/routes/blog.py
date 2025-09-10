# app/routes/blog.py
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, status
from app.database import get_db, serialize_id
from ..utils.auth import get_current_user
from datetime import datetime, timezone
from bson import ObjectId
from ..utils.cloudinary import upload_on_cloudinary, delete_from_cloudinary
from ..utils.ApiResponse import ApiResponse

router = APIRouter()

@router.post("/create")
async def create_blog(
    title: str = Form(...),
    content: str = Form(...),
    image: UploadFile = File(None),
    user: dict = Depends(get_current_user)
):
    file = None
    if image:
        file = upload_on_cloudinary(image)

    blog = {
        "title": title,
        "content": content,
        "image": file,
        "author_id": user["_id"],
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    }

    result = await get_db()["blogs"].insert_one(blog)
    return ApiResponse(200, "Blog uploaded", serialize_id(blog))

@router.put("/{blog_id}")
async def update_blog(
    blog_id: str,
    title: str = Form(...),
    content: str = Form(...),
    image: UploadFile = File(None),
    user: dict = Depends(get_current_user)   # ✅ Auth
):
    blog = await get_db()["blogs"].find_one({"_id": ObjectId(blog_id)})
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if str(blog["author_id"]) != user["_id"]:
        raise HTTPException(status_code=403, detail="Not allowed to update this blog")

    file = blog.get("image")

    if image:
        new_file = upload_on_cloudinary(image)
        delete_from_cloudinary(file.get("public_id"))
        file=new_file

    updated_blog = {
        "title": title,
        "content": content,
        "image": file,
        "updated_at": datetime.now(timezone.utc)
    }

    await get_db()["blogs"].update_one({"_id": ObjectId(blog_id)}, {"$set": updated_blog})

    updated_blog = await get_db()["blogs"].find_one({"_id": ObjectId(blog_id)})
    updated_blog["author_id"] = str(updated_blog["author_id"])

    return ApiResponse(200, "Blog updated", serialize_id(updated_blog))

@router.delete("/{blog_id}")
async def delete_blog(blog_id: str, user: dict = Depends(get_current_user)):
    blog = await get_db()["blogs"].find_one({"_id": ObjectId(blog_id)})

    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if str(blog["author_id"]) != user["_id"]:
        raise HTTPException(status_code=403, detail="Not allowed to delete this blog")

    await get_db()["blogs"].delete_one({"_id": ObjectId(blog_id)})

    blog["author_id"]=str(blog["author_id"])

    return ApiResponse(200, "Blog deleted", serialize_id(blog))

@router.get("/")
async def get_all_blogs():
    blogs = await get_db()["blogs"].find().to_list(100)

    for blog in blogs:
        blog["_id"] = str(blog["_id"])

    return ApiResponse(200, "All blogs", blogs)

@router.get("/{blog_id}")
async def get_blog(blog_id: str):
    blog = await get_db()["blogs"].find_one({"_id": ObjectId(blog_id)})

    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    
    return ApiResponse(200, "Blog found", serialize_id(blog))