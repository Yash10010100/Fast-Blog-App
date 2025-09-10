# models/blog.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone
from time import timezone

timezone=timezone()

class Blog(BaseModel):
    title: str
    content: str
    author_id: str   # reference to user _id
    image: Optional[dict] = None   # cloudinary url
    created_at: datetime = datetime.now(timezone.utc)
    updated_at: Optional[datetime] = datetime.now(timezone.utc)