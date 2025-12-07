from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer
from ..auth import get_current_user 
from ..models import UserUpdate, UserOut
from ..db import db
from bson import ObjectId
from ..utils import PyObjectId

router = APIRouter(prefix="/users", tags=["Users"])

# Add HTTPBearer for Swagger UI lock icon
security = HTTPBearer()

@router.get("/me", response_model=UserOut, dependencies=[Depends(security)])
async def get_me(current_user: dict = Depends(get_current_user)):
    """
    Get current user profile
    
    **Requires:** Bearer token in Authorization header
    """
    # current_user already has password removed and _id converted to string
    # from get_current_user() function
    return current_user

@router.put("/me", response_model=UserOut, dependencies=[Depends(security)])
async def update_me(payload: UserUpdate, current_user: dict = Depends(get_current_user)):
    """
    Update current user profile
    
    **Requires:** Bearer token in Authorization header
    """
    # Get only non-None fields from payload
    update_data = {k: v for k, v in payload.model_dump().items() if v is not None}
    
    if not update_data:
        raise HTTPException(400, "No fields to update")
    
    # Check email uniqueness if email is being updated
    if "email" in update_data:
        existing = await db.users.find_one({
            "email": update_data["email"], 
            "_id": {"$ne": PyObjectId(current_user["_id"])}
        })
        if existing:
            raise HTTPException(400, "Email already in use")
    
    # Update user in database
    await db.users.update_one(
        {"_id": PyObjectId(current_user["_id"])}, 
        {"$set": update_data}
    )
    
    # Retrieve updated user
    user = await db.users.find_one({"_id": PyObjectId(current_user["_id"])})
    user.pop("password", None)
    user["_id"] = str(user["_id"])
    
    return user
