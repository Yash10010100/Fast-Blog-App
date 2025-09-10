import cloudinary
import cloudinary.uploader
import cloudinary.api
import os
from datetime import datetime ,timezone

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True
)

def upload_on_cloudinary(image):
    upload_result = cloudinary.uploader.upload(
        image.file,
        folder="fastapi_blogs",   # optional folder name
        public_id=f"blog_{datetime.now(timezone.utc).timestamp()}",
        resource_type="image"
    )

    return {
        "url": upload_result.get("secure_url"),
        "public_id": upload_result.get("public_id")
    }

def delete_from_cloudinary(public_id):
    return cloudinary.uploader.destroy(public_id)