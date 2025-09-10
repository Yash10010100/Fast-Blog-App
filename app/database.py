import motor.motor_asyncio
from fastapi import HTTPException
from bson import ObjectId
import os
from .config import settings

client = None
db = None

async def connect_db():
    global client, db
    client = motor.motor_asyncio.AsyncIOMotorClient(settings.MONGO_URI)
    db = client[settings.DB_NAME]
    print("✅ Connected to MongoDB")

async def close_db():
    global client
    client.close()
    print("❌ MongoDB connection closed")

# Helper to convert ObjectId to string
def serialize_id(doc):
    doc["_id"] = str(doc["_id"])
    return doc

def get_db():
    return db
