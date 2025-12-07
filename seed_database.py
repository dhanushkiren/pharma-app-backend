"""
Database Seeding Script - Updated for your API structure
Run this script to populate the database with initial products and partners
Usage: python seed_database.py
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB connection
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "pharma_db")

# Sample Products Data (matching your ProductIn model)
PRODUCTS = [
    {
        "name": "Paracetamol",
        "brandname": "Crocin",
        "quantity": 100,
        "price": 25.0,
        "description": "Effective pain reliever and fever reducer - 500mg tablets",
        "image_url": "/uploads/products/paracetamol.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Vitamin D3",
        "brandname": "HealthKart",
        "quantity": 60,
        "price": 180.0,
        "description": "Essential vitamin D supplement for bone health - 60 capsules",
        "image_url": "/uploads/products/vitamin_d3.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Hand Sanitizer",
        "brandname": "Dettol",
        "quantity": 200,
        "price": 120.0,
        "description": "70% alcohol-based hand sanitizer - 500ml bottle",
        "image_url": "/uploads/products/sanitizer.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Digital Thermometer",
        "brandname": "Dr Trust",
        "quantity": 50,
        "price": 250.0,
        "description": "Accurate digital temperature measurement with LED display",
        "image_url": "/uploads/products/thermometer.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Cough Syrup",
        "brandname": "Benadryl",
        "quantity": 150,
        "price": 95.0,
        "description": "Relief from cough and cold symptoms - 100ml bottle",
        "image_url": "/uploads/products/cough_syrup.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Face Masks",
        "brandname": "3M",
        "quantity": 500,
        "price": 300.0,
        "description": "3-layer surgical face masks - Pack of 50",
        "image_url": "/uploads/products/face_mask.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Amoxicillin",
        "brandname": "Amoxil",
        "quantity": 80,
        "price": 150.0,
        "description": "Broad-spectrum antibiotic - 250mg capsules, 10 strips",
        "image_url": "/uploads/products/amoxicillin.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Omeprazole",
        "brandname": "Omez",
        "quantity": 120,
        "price": 85.0,
        "description": "Reduces stomach acid production - 20mg capsules",
        "image_url": "/uploads/products/omeprazole.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "BP Monitor",
        "brandname": "Omron",
        "quantity": 30,
        "price": 1200.0,
        "description": "Digital blood pressure monitor with memory function",
        "image_url": "/uploads/products/bp_monitor.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Multivitamin",
        "brandname": "Revital",
        "quantity": 100,
        "price": 450.0,
        "description": "Complete daily multivitamin supplement - 30 capsules",
        "image_url": "/uploads/products/multivitamin.jpg",
        "created_at": datetime.utcnow().isoformat()
    }
]

# Sample Partners Data
PARTNERS = [
    {
        "name": "Apollo Pharmacy",
        "type": "Pharmacy",
        "address": "123 MG Road, Bangalore, Karnataka 560001",
        "phone": "9876543210",
        "email": "contact@apollopharmacy.com",
        "image_url": "/uploads/partners/apollo.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Fortis Hospital",
        "type": "Hospital",
        "address": "154 Bannerghatta Road, Bangalore, Karnataka 560076",
        "phone": "9876543211",
        "email": "info@fortishospital.com",
        "image_url": "/uploads/partners/fortis.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "MedPlus Pharmacy",
        "type": "Pharmacy",
        "address": "45 Koramangala, Bangalore, Karnataka 560034",
        "phone": "9876543212",
        "email": "support@medplus.com",
        "image_url": "/uploads/partners/medplus.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "HealthCare Clinic",
        "type": "Clinic",
        "address": "78 Indiranagar, Bangalore, Karnataka 560038",
        "phone": "9876543213",
        "email": "clinic@healthcare.com",
        "image_url": "/uploads/partners/healthcare.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Manipal Hospital",
        "type": "Hospital",
        "address": "98 HAL Airport Road, Bangalore, Karnataka 560017",
        "phone": "9876543214",
        "email": "info@manipalhospital.com",
        "image_url": "/uploads/partners/manipal.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Thyrocare Diagnostics",
        "type": "Diagnostic Center",
        "address": "56 Whitefield, Bangalore, Karnataka 560066",
        "phone": "9876543215",
        "email": "info@thyrocare.com",
        "image_url": "/uploads/partners/thyrocare.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "1mg Labs",
        "type": "Diagnostic Center",
        "address": "34 HSR Layout, Bangalore, Karnataka 560102",
        "phone": "9876543216",
        "email": "labs@1mg.com",
        "image_url": "/uploads/partners/1mg.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Wellness Forever",
        "type": "Pharmacy",
        "address": "89 JP Nagar, Bangalore, Karnataka 560078",
        "phone": "9876543217",
        "email": "care@wellnessforever.com",
        "image_url": "/uploads/partners/wellness.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "Family Care Clinic",
        "type": "Clinic",
        "address": "23 Jayanagar, Bangalore, Karnataka 560041",
        "phone": "9876543218",
        "email": "contact@familycare.com",
        "image_url": "/uploads/partners/familycare.jpg",
        "created_at": datetime.utcnow().isoformat()
    },
    {
        "name": "SRL Diagnostics",
        "type": "Diagnostic Center",
        "address": "67 Electronic City, Bangalore, Karnataka 560100",
        "phone": "9876543219",
        "email": "support@srldiagnostics.com",
        "image_url": "/uploads/partners/srl.jpg",
        "created_at": datetime.utcnow().isoformat()
    }
]


async def seed_database():
    """Seed the database with initial products and partners"""
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DATABASE_NAME]
    
    print("🌱 Starting database seeding...")
    
    try:
        # Clear existing data (optional - comment out if you want to keep existing data)
        print("📦 Clearing existing products...")
        await db.products.delete_many({})
        
        print("🤝 Clearing existing partners...")
        await db.partners.delete_many({})
        
        # Insert products
        print(f"📦 Inserting {len(PRODUCTS)} products...")
        result = await db.products.insert_many(PRODUCTS)
        print(f"✅ Successfully inserted {len(result.inserted_ids)} products")
        
        # Insert partners
        print(f"🤝 Inserting {len(PARTNERS)} partners...")
        result = await db.partners.insert_many(PARTNERS)
        print(f"✅ Successfully inserted {len(result.inserted_ids)} partners")
        
        print("\n🎉 Database seeding completed successfully!")
        
        # Display summary
        product_count = await db.products.count_documents({})
        partner_count = await db.partners.count_documents({})
        
        print(f"\n📊 Database Summary:")
        print(f"   - Total Products: {product_count}")
        print(f"   - Total Partners: {partner_count}")
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
    finally:
        client.close()


if __name__ == "__main__":
    asyncio.run(seed_database())