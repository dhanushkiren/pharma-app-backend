# ============================================
# FILE: app/routers/partners_router.py
# ============================================
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from ..db import db
from ..utils import ensure_upload_folder, now_iso
from bson import ObjectId
from typing import Optional
import shutil
import os

router = APIRouter(prefix="/partners", tags=["Partners"])
UPLOAD_DIR = "uploads/partners"
ensure_upload_folder(UPLOAD_DIR)

@router.post("/")
async def create_partner(
    name: str = Form(...),
    type: str = Form(...),
    address: str = Form(...),
    phone: str = Form(...),
    email: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    """
    Create a new partner
    """
    doc = {
        "name": name,
        "type": type,
        "address": address,
        "phone": phone,
        "email": email,
        "created_at": now_iso()
    }
    
    # Handle image upload
    if image and image.filename:
        ext = os.path.splitext(image.filename)[1]
        fname = f"{str(ObjectId())}{ext}"
        path = os.path.join(UPLOAD_DIR, fname)
        with open(path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        doc["image_url"] = f"/uploads/partners/{fname}"
    
    # Insert into database
    res = await db.partners.insert_one(doc)
    
    # Retrieve and return created partner
    p = await db.partners.find_one({"_id": res.inserted_id})
    p["_id"] = str(p["_id"])
    return p

@router.get("/")
async def list_partners(skip: int = 0, limit: int = 100):
    """
    Get list of all partners (No response validation)
    """
    cursor = db.partners.find().skip(skip).limit(limit)
    items = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        items.append(doc)
    return items

@router.get("/{id}")
async def get_partner(id: str):
    """
    Get a single partner by ID
    """
    if not ObjectId.is_valid(id):
        raise HTTPException(400, "Invalid partner ID")
    
    doc = await db.partners.find_one({"_id": ObjectId(id)})
    if not doc:
        raise HTTPException(404, "Partner not found")
    
    doc["_id"] = str(doc["_id"])
    return doc

@router.put("/{id}")
async def update_partner(
    id: str,
    name: str = Form(...),
    type: str = Form(...),
    address: str = Form(...),
    phone: str = Form(...),
    email: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    """
    Update a partner
    """
    if not ObjectId.is_valid(id):
        raise HTTPException(400, "Invalid partner ID")
    
    update_data = {
        "name": name,
        "type": type,
        "address": address,
        "phone": phone,
        "email": email
    }
    
    # Handle image upload
    if image and image.filename:
        ext = os.path.splitext(image.filename)[1]
        fname = f"{str(ObjectId())}{ext}"
        path = os.path.join(UPLOAD_DIR, fname)
        with open(path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        update_data["image_url"] = f"/uploads/partners/{fname}"
    
    # Update in database
    result = await db.partners.update_one(
        {"_id": ObjectId(id)}, 
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(404, "Partner not found")
    
    # Retrieve and return updated partner
    doc = await db.partners.find_one({"_id": ObjectId(id)})
    doc["_id"] = str(doc["_id"])
    return doc

@router.delete("/{id}")
async def delete_partner(id: str):
    """
    Delete a partner
    """
    if not ObjectId.is_valid(id):
        raise HTTPException(400, "Invalid partner ID")
    
    res = await db.partners.delete_one({"_id": ObjectId(id)})
    if res.deleted_count == 0:
        raise HTTPException(404, "Partner not found")
    
    return {"deleted": True, "message": "Partner deleted successfully"}