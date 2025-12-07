from bson import ObjectId
from fastapi import HTTPException
from datetime import datetime
import os

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise HTTPException(status_code=400, detail="Invalid ObjectId")
        return ObjectId(v)

def ensure_upload_folder(path="uploads"):
    if not os.path.exists(path):
        os.makedirs(path)

def now_iso():
    return datetime.utcnow().isoformat()
