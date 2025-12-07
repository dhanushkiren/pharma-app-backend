# ============================================
# FILE: app/routers/products_router.py (PUBLIC - NO AUTH)
# ============================================
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from ..db import db
from ..models import ProductIn, ProductOut
from ..utils import ensure_upload_folder, now_iso
from bson import ObjectId
from typing import Optional
import shutil
import os

router = APIRouter(prefix="/products", tags=["Products (Public)"])
UPLOAD_DIR = "uploads/products"
ensure_upload_folder(UPLOAD_DIR)

@router.post("/", response_model=ProductOut)
async def create_product(
    name: str = Form(...),
    brandname: str = Form(...),
    quantity: int = Form(...),
    price: float = Form(...),
    description: str = Form(...),
    image: Optional[UploadFile] = File(None)
):
    """
    Create a new product (Public endpoint - No authentication required)
    
    **Note:** Use form-data, not JSON for file uploads
    """
    doc = {
        "name": name,
        "brandname": brandname,
        "quantity": quantity,
        "price": price,
        "description": description,
        "created_at": now_iso()
    }
    
    # Handle image upload
    if image and image.filename:
        ext = os.path.splitext(image.filename)[1]
        fname = f"{str(ObjectId())}{ext}"
        path = os.path.join(UPLOAD_DIR, fname)
        with open(path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        doc["image_url"] = f"/uploads/products/{fname}"
    
    # Insert into database
    res = await db.products.insert_one(doc)
    
    # Retrieve and return created product
    p = await db.products.find_one({"_id": res.inserted_id})
    p["_id"] = str(p["_id"])
    return p

@router.get("/", response_model=list[ProductOut])
async def list_products(skip: int = 0, limit: int = 50):
    """
    Get list of all products (Public endpoint - No authentication required)
    """
    cursor = db.products.find().skip(skip).limit(limit)
    items = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        items.append(doc)
    return items

@router.get("/{id}", response_model=ProductOut)
async def get_product(id: str):
    """
    Get a single product by ID (Public endpoint - No authentication required)
    """
    if not ObjectId.is_valid(id):
        raise HTTPException(400, "Invalid product ID")
    
    doc = await db.products.find_one({"_id": ObjectId(id)})
    if not doc:
        raise HTTPException(404, "Product not found")
    
    doc["_id"] = str(doc["_id"])
    return doc

@router.put("/{id}", response_model=ProductOut)
async def update_product(
    id: str,
    name: str = Form(...),
    brandname: str = Form(...),
    quantity: int = Form(...),
    price: float = Form(...),
    description: str = Form(...),
    image: Optional[UploadFile] = File(None)
):
    """
    Update a product (Public endpoint - No authentication required)
    
    **Note:** In production, you should protect this endpoint!
    """
    if not ObjectId.is_valid(id):
        raise HTTPException(400, "Invalid product ID")
    
    update_data = {
        "name": name,
        "brandname": brandname,
        "quantity": quantity,
        "price": price,
        "description": description
    }
    
    # Handle image upload
    if image and image.filename:
        ext = os.path.splitext(image.filename)[1]
        fname = f"{str(ObjectId())}{ext}"
        path = os.path.join(UPLOAD_DIR, fname)
        with open(path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        update_data["image_url"] = f"/uploads/products/{fname}"
    
    # Update in database
    result = await db.products.update_one(
        {"_id": ObjectId(id)}, 
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(404, "Product not found")
    
    # Retrieve and return updated product
    doc = await db.products.find_one({"_id": ObjectId(id)})
    doc["_id"] = str(doc["_id"])
    return doc

@router.delete("/{id}", response_model=dict)
async def delete_product(id: str):
    """
    Delete a product (Public endpoint - No authentication required)
    
    **Warning:** In production, you should protect this endpoint!
    """
    if not ObjectId.is_valid(id):
        raise HTTPException(400, "Invalid product ID")
    
    res = await db.products.delete_one({"_id": ObjectId(id)})
    if res.deleted_count == 0:
        raise HTTPException(404, "Product not found")
    
    return {"deleted": True, "message": "Product deleted successfully"}