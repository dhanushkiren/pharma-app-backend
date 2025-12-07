# ============================================
# FILE: app/deps.py (UPDATED)
# ============================================
"""
Dependency functions for FastAPI endpoints
This file provides backward compatibility by aliasing
the authentication function from auth.py
"""

from fastapi import Depends
from .auth import get_current_user

# Alias for backward compatibility with existing code
async def get_user(current_user: dict = Depends(get_current_user)):
    """
    Get current authenticated user
    
    This is an alias for get_current_user() from auth.py
    Maintains backward compatibility with existing routers
    
    Returns:
        dict: Current user data with _id as string and password removed
    """
    return current_user

# You can add other dependency functions here as needed
# For example:

async def get_admin_user(current_user: dict = Depends(get_current_user)):
    """
    Get current user and verify they are an admin
    
    Usage:
        @router.get("/admin-only")
        async def admin_endpoint(admin: dict = Depends(get_admin_user)):
            ...
    """
    from fastapi import HTTPException, status
    
    # Check if user has admin role (add is_admin field to your user model)
    if not current_user.get("is_admin", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user