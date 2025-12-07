from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from ..models import UserIn, Token, LoginRequest
from ..db import db
from ..auth import hash_password, verify_password, create_access_token, get_current_user
from ..utils import now_iso

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Optional: Add HTTPBearer for Swagger UI lock icon
security = HTTPBearer()

@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserIn):
    """Register a new user account"""
    # Check if email already exists
    if await db.users.find_one({"email": user_data.email}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if username already exists
    if await db.users.find_one({"username": user_data.username}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    # Create user document
    doc = user_data.model_dump()
    doc["password"] = hash_password(doc.pop("password"))
    doc["created_at"] = now_iso()
    
    # Insert user into database
    result = await db.users.insert_one(doc)
    
    # Retrieve created user
    user = await db.users.find_one({"_id": result.inserted_id})
    user.pop("password", None)
    user["_id"] = str(user["_id"])
    
    return {
        "message": "User registered successfully",
        "user": user
    }

@router.post("/token", response_model=Token)
async def login(credentials: LoginRequest):
    """
    Login to get JWT access token
    
    **Usage:**
    1. Call this endpoint with username/password
    2. Copy the access_token from response
    3. Click the "Authorize" 🔒 button in Swagger UI
    4. Paste token as: Bearer <your_token>
    """
    # Find user by username or email
    user = await db.users.find_one({
        "$or": [
            {"username": credentials.username},
            {"email": credentials.username}
        ]
    })
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    if not verify_password(credentials.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    # Create JWT access token
    access_token = create_access_token({"sub": str(user["_id"])})
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/me", dependencies=[Depends(security)])
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    Get current authenticated user information (Protected Route)
    
    **Requires:** Bearer token in Authorization header
    """
    return {
        "message": "Authentication successful",
        "user": current_user
    }

