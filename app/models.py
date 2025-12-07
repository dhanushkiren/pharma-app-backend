
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List
from .utils import PyObjectId
from datetime import datetime

# ========== Login/Auth Models ==========

class UserIn(BaseModel):
    """Model for user registration"""
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    email: EmailStr = Field(..., description="Valid email address")
    mobile: str = Field(..., min_length=10, max_length=15, description="Phone number")
    password: str = Field(..., min_length=6, description="Password (min 6 characters)")
    address: Optional[str] = Field(None, description="Delivery address")
    role: str = Field(default="user")  # Default role
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "johndoe",
                "email": "john@example.com",
                "mobile": "1234567890",
                "password": "securepass123",
                "address": "123 Main Street, City"
            }
        }

class LoginRequest(BaseModel):
    """Model for login credentials"""
    username: str = Field(..., description="Username or email")
    password: str = Field(..., description="Password")
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "johndoe",
                "password": "securepass123"
            }
        }

class Token(BaseModel):
    """Model for JWT token response"""
    access_token: str
    token_type: str = "bearer"
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer"
            }
        }

class UserOut(BaseModel):
    """Model for user response (without password)"""
    id: str = Field(alias="_id")
    username: str
    email: str
    mobile: str
    address: Optional[str] = None
    role: str = Field(default="user", description="User role: 'user' or 'admin'")
    created_at: str
    
    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "_id": "674b1234567890abcdef1234",
                "username": "johndoe",
                "email": "john@example.com",
                "mobile": "1234567890",
                "address": "123 Main Street",
                "role": "user",
                "created_at": "2024-11-30T10:30:00"
            }
        }

class UserUpdate(BaseModel):
    """Model for updating user profile"""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    mobile: Optional[str] = Field(None, min_length=10, max_length=15)
    address: Optional[str] = None
    # role is NOT included - cannot be changed via API (only manually in DB)
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "newemail@example.com",
                "mobile": "9876543210",
                "address": "456 New Street, City"
            }
        }

# ============================================
# Product Models
# ============================================

class ProductIn(BaseModel):
    """Model for creating/updating products"""
    name: str = Field(..., min_length=1, description="Product name")
    brandname: str = Field(..., min_length=1, description="Brand name")
    quantity: int = Field(..., ge=0, description="Available stock quantity")
    price: float = Field(..., gt=0, description="Product price")
    description: str = Field(..., min_length=1, description="Product description")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Paracetamol 500mg",
                "brandname": "Acme Pharma",
                "quantity": 100,
                "price": 2.99,
                "description": "Effective pain relief and fever reducer"
            }
        }

class ProductOut(BaseModel):
    """Model for product response"""
    id: str = Field(alias="_id")
    name: str
    brandname: str
    quantity: int
    price: float
    description: str
    image_url: Optional[str] = None
    created_at: str
    
    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "_id": "674b1234567890abcdef1234",
                "name": "Paracetamol 500mg",
                "brandname": "Acme Pharma",
                "quantity": 100,
                "price": 2.99,
                "description": "Effective pain relief and fever reducer",
                "image_url": "/uploads/products/674b9876543210fedcba4321.jpg",
                "created_at": "2024-11-30T10:30:00"
            }
        }

# ============================================
# Partner Models
# ============================================

class PartnerIn(BaseModel):
    """Model for creating/updating partners"""
    name: str = Field(..., min_length=1, description="Partner name")
    details: str = Field(..., min_length=1, description="Partner details")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "City Pharmacy Network",
                "details": "24/7 pharmacy services with home delivery"
            }
        }

class PartnerOut(BaseModel):
    """Model for partner response"""
    id: str = Field(alias="_id")
    name: str
    details: str
    image_url: Optional[str] = None
    created_at: str
    
    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "_id": "674b1234567890abcdef5678",
                "name": "City Pharmacy Network",
                "details": "24/7 pharmacy services with home delivery",
                "image_url": "/uploads/partners/674b1111222233334444.jpg",
                "created_at": "2024-11-30T10:30:00"
            }
        }

# ============================================
# Cart Models
# ============================================

class CartItem(BaseModel):
    """Model for adding/updating cart items"""
    product_id: str = Field(..., description="Product ID to add to cart")
    quantity: int = Field(..., gt=0, description="Quantity (must be greater than 0)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "674b1234567890abcdef1234",
                "quantity": 2
            }
        }

class ProductSnapshot(BaseModel):
    """Model for product details in cart"""
    id: str = Field(alias="_id")
    name: str
    brandname: str
    price: float
    quantity: int
    description: str
    image_url: Optional[str] = None
    
    class Config:
        populate_by_name = True

class CartItemResponse(BaseModel):
    """Model for cart item in response"""
    product_id: str
    product: dict
    quantity: int
    subtotal: float
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "674b1234567890abcdef1234",
                "product": {
                    "_id": "674b1234567890abcdef1234",
                    "name": "Paracetamol 500mg",
                    "brandname": "Acme Pharma",
                    "price": 2.99,
                    "quantity": 98,
                    "description": "Pain relief medicine",
                    "image_url": "/uploads/products/image.jpg"
                },
                "quantity": 2,
                "subtotal": 5.98
            }
        }

class CartResponse(BaseModel):
    """Model for complete cart response"""
    items: List[CartItemResponse]
    total_items: int
    total_price: float
    
    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "product_id": "674b1234567890abcdef1234",
                        "product": {
                            "_id": "674b1234567890abcdef1234",
                            "name": "Paracetamol 500mg",
                            "brandname": "Acme Pharma",
                            "price": 2.99,
                            "quantity": 98,
                            "description": "Pain relief medicine"
                        },
                        "quantity": 2,
                        "subtotal": 5.98
                    }
                ],
                "total_items": 2,
                "total_price": 5.98
            }
        }