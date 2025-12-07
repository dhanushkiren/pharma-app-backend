# app/main.py
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .routers import (
    auth_router, 
    users_router, 
    products_router, 
    cart_router, 
    partners_router,
    prescriptions_router  # ADD THIS
)
from .db import db
from .utils import ensure_upload_folder
import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(title="Pharma / Ecom Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount uploads folders to serve images
ensure_upload_folder("uploads/products")
ensure_upload_folder("uploads/partners")
ensure_upload_folder("uploads/prescriptions")  # ADD THIS
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(auth_router.router)
app.include_router(users_router.router)
app.include_router(products_router.router)
app.include_router(cart_router.router)
app.include_router(partners_router.router)
app.include_router(prescriptions_router.router)  # ADD THIS

@app.on_event("startup")
async def startup_seed():
    # Create indexes
    await db.users.create_index("email", unique=True)
    await db.users.create_index("username", unique=True)
    
    # Seed products
    if await db.products.count_documents({}) == 0:
        sample_products = [
            {
                "name": "Paracetamol 500mg",
                "brandname": "Acme Pharma",
                "quantity": 100,
                "price": 1.5,
                "description": "Pain reliever",
                "created_at": __import__("datetime").datetime.utcnow().isoformat()
            },
            {
                "name": "Multivitamin",
                "brandname": "HealthPlus",
                "quantity": 50,
                "price": 5.99,
                "description": "Daily vitamins",
                "created_at": __import__("datetime").datetime.utcnow().isoformat()
            }
        ]
        await db.products.insert_many(sample_products)
    
    # Seed partners
    if await db.partners.count_documents({}) == 0:
        await db.partners.insert_one({
            "name": "Local Pharmacy",
            "details": "24/7 partner",
            "created_at": __import__("datetime").datetime.utcnow().isoformat()
        })
    
    # Create prescription collection index
    await db.prescriptions.create_index("user_id")
    await db.prescriptions.create_index("uploaded_at")

@app.get("/")
async def root():
    return {"msg": "Pharma Backend up. Read docs at /docs"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)