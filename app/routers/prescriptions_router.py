# routers/prescriptions_router.py
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import shutil
import os
from datetime import datetime
from bson import ObjectId
from ..db import db
from ..auth import get_current_user
import uuid
import aiofiles
from typing import Optional
from pydantic import BaseModel
from jose import jwt, JWTError
from dotenv import load_dotenv

load_dotenv()

# Import JWT settings from environment (same as auth.py)
JWT_SECRET = os.getenv("JWT_SECRET", "change_me_to_something_secure")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

router = APIRouter(prefix="/prescriptions", tags=["prescriptions"])
security = HTTPBearer(auto_error=False)  # auto_error=False makes it optional
UPLOAD_DIR = "uploads/prescriptions"

# Ensure upload directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Response models for better Swagger documentation
class UploadResponse(BaseModel):
    success: bool
    logged_in: bool
    message: str
    prescription_id: Optional[str] = None
    file_url: Optional[str] = None
    status: Optional[str] = None
    warning: Optional[str] = None


# Optional authentication dependency
async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
):
    """
    Optional authentication - returns user if logged in, None otherwise
    """
    if not credentials:
        return None
    
    try:
        # Extract the token string from credentials
        token = credentials.credentials
        
        # Verify token (same logic as auth.py)
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        
        if not user_id:
            return None
        
        # Get user from database
        user = await db.users.find_one({"_id": ObjectId(user_id)})
        
        if not user:
            return None
        
        # Return user without password (same as auth.py)
        user.pop("password", None)
        user["_id"] = str(user["_id"])
        
        # Ensure role is present (set default if missing)
        if "role" not in user:
            user["role"] = "user"
        
        return user
        
    except (JWTError, Exception) as e:
        # If authentication fails, return None instead of raising error
        print(f"Auth failed: {e}")
        return None


@router.post("/upload", response_model=UploadResponse, status_code=201)
async def upload_prescription(
    file: UploadFile = File(...),
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Upload a prescription image
    - If user is logged in: saves to database and storage
    - If user is not logged in: returns warning message
    """
    try:
        # Check if user is logged in
        if not current_user:
            return UploadResponse(
                success=False,
                logged_in=False,
                message="The prescription will not be stored without login. Please login to save your prescription securely.",
                warning="Your prescription data will not be saved on the server."
            )

        # File validation
        if not file:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Validate file type
        allowed_types = ["image/jpeg", "image/png", "image/jpg"]
        content_type = file.content_type.lower() if file.content_type else ""
        
        if content_type not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Only JPEG and PNG images are allowed. Received: {content_type}"
            )

        # Validate file size (max 10MB)
        MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
        file_content = await file.read()
        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large. Max size is 10MB")
        
        # Reset file pointer for saving
        await file.seek(0)

        # Generate unique filename
        file_ext = os.path.splitext(file.filename)[1] if file.filename else ".jpg"
        if not file_ext:
            file_ext = ".jpg"
        
        unique_filename = f"prescription_{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)

        # Save file
        async with aiofiles.open(file_path, 'wb') as buffer:
            await buffer.write(file_content)

        # Create prescription record in database
        prescription_doc = {
            "user_id": ObjectId(current_user["_id"]),
            "username": current_user["username"],
            "email": current_user["email"],
            "mobile": current_user.get("mobile"),
            "filename": unique_filename,
            "file_path": f"/uploads/prescriptions/{unique_filename}",
            "original_filename": file.filename,
            "file_size": len(file_content),
            "content_type": content_type,
            "status": "pending",
            "uploaded_at": datetime.utcnow().isoformat(),
            "notes": None,
        }

        result = await db.prescriptions.insert_one(prescription_doc)
        prescription_id = str(result.inserted_id)

        return UploadResponse(
            success=True,
            logged_in=True,
            message="Prescription uploaded successfully",
            prescription_id=prescription_id,
            file_url=f"/uploads/prescriptions/{unique_filename}",
            status="pending"
        )

    except HTTPException as e:
        if 'file_path' in locals() and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        raise e
    except Exception as e:
        if 'file_path' in locals() and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/my-prescriptions")
async def get_user_prescriptions(current_user: dict = Depends(get_current_user)):
    """
    Get all prescriptions uploaded by current user
    """
    try:
        prescriptions = await db.prescriptions.find(
            {"user_id": ObjectId(current_user["_id"])}
        ).sort("uploaded_at", -1).to_list(None)

        for prescription in prescriptions:
            prescription["_id"] = str(prescription["_id"])
            prescription["user_id"] = str(prescription["user_id"])

        return {
            "success": True,
            "count": len(prescriptions),
            "prescriptions": prescriptions
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{prescription_id}")
async def get_prescription(
    prescription_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get specific prescription (only if user is owner or admin)
    """
    try:
        prescription = await db.prescriptions.find_one(
            {"_id": ObjectId(prescription_id)}
        )

        if not prescription:
            raise HTTPException(status_code=404, detail="Prescription not found")

        if (str(prescription["user_id"]) != current_user["_id"] and 
            current_user.get("role") != "admin"):
            raise HTTPException(status_code=403, detail="Not authorized")

        prescription["_id"] = str(prescription["_id"])
        prescription["user_id"] = str(prescription["user_id"])

        return {
            "success": True,
            "prescription": prescription
        }

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{prescription_id}/status")
async def update_prescription_status(
    prescription_id: str,
    status: str,
    notes: str = None,
    current_user: dict = Depends(get_current_user)
):
    """
    Update prescription status (admin only)
    """
    try:
        if current_user.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Only admins can update prescription status")

        if status not in ["pending", "approved", "rejected"]:
            raise HTTPException(status_code=400, detail="Invalid status")

        result = await db.prescriptions.update_one(
            {"_id": ObjectId(prescription_id)},
            {"$set": {
                "status": status,
                "notes": notes,
                "updated_at": datetime.utcnow().isoformat(),
                "updated_by": current_user["username"]
            }}
        )

        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Prescription not found")

        return {
            "success": True,
            "message": f"Prescription status updated to {status}"
        }

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{prescription_id}")
async def delete_prescription(
    prescription_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Delete prescription (only if user is owner)
    """
    try:
        prescription = await db.prescriptions.find_one(
            {"_id": ObjectId(prescription_id)}
        )

        if not prescription:
            raise HTTPException(status_code=404, detail="Prescription not found")

        if str(prescription["user_id"]) != current_user["_id"]:
            raise HTTPException(status_code=403, detail="Not authorized")

        file_path = os.path.join(UPLOAD_DIR, prescription["filename"])
        if os.path.exists(file_path):
            os.remove(file_path)

        await db.prescriptions.delete_one({"_id": ObjectId(prescription_id)})

        return {
            "success": True,
            "message": "Prescription deleted successfully"
        }

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))