from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer
from ..auth import get_current_user  # ✅ Use authentication from auth.py
from ..db import db
from bson import ObjectId
from ..models import CartItem, CartItemResponse, CartResponse
from ..utils import now_iso, PyObjectId

router = APIRouter(prefix="/cart", tags=["Cart (Protected)"])

# Add HTTPBearer for Swagger UI lock icon
security = HTTPBearer()

@router.get("/", response_model=CartResponse, dependencies=[Depends(security)])
async def get_cart(current_user: dict = Depends(get_current_user)):
    """
    Get current user's cart
    
    **Requires:** Bearer token in Authorization header
    **Returns:** List of cart items with product details
    """
    # Find cart by user_id (which is already a string from get_current_user)
    cart = await db.carts.find_one({"user_id": current_user["_id"]})
    
    if not cart:
        return {"items": [], "total_items": 0, "total_price": 0.0}
    
    items = []
    total_items = 0
    total_price = 0.0
    
    for cart_item in cart.get("items", []):
        # Fetch product details
        prod = await db.products.find_one({"_id": ObjectId(cart_item["product_id"])})
        if prod:
            prod["_id"] = str(prod["_id"])
            quantity = cart_item["quantity"]
            subtotal = prod["price"] * quantity
            
            items.append({
                "product_id": cart_item["product_id"],
                "product": prod,
                "quantity": quantity,
                "subtotal": subtotal
            })
            
            total_items += quantity
            total_price += subtotal
    
    return {
        "items": items,
        "total_items": total_items,
        "total_price": round(total_price, 2)
    }

@router.post("/add", response_model=dict, dependencies=[Depends(security)])
async def add_to_cart(item: CartItem, current_user: dict = Depends(get_current_user)):
    """
    Add item to cart or increase quantity if already exists
    
    **Requires:** Bearer token in Authorization header
    
    **Request Body:**
    ```json
    {
        "product_id": "674b1234567890abcdef1234",
        "quantity": 2
    }
    ```
    """
    # Validate product_id
    if not ObjectId.is_valid(item.product_id):
        raise HTTPException(400, "Invalid product ID")
    
    # Check if product exists
    prod = await db.products.find_one({"_id": ObjectId(item.product_id)})
    if not prod:
        raise HTTPException(404, "Product not found")
    
    # Check if product has enough stock
    if prod["quantity"] < item.quantity:
        raise HTTPException(400, f"Insufficient stock. Available: {prod['quantity']}")
    
    user_id = current_user["_id"]  # Already a string
    
    # Find or create cart
    cart = await db.carts.find_one({"user_id": user_id})
    
    if not cart:
        # Create new cart
        cart_doc = {
            "user_id": user_id,
            "items": [{
                "product_id": item.product_id,
                "quantity": item.quantity
            }],
            "created_at": now_iso(),
            "updated_at": now_iso()
        }
        await db.carts.insert_one(cart_doc)
        return {
            "success": True,
            "message": f"Added {item.quantity} item(s) to cart",
            "action": "created"
        }
    
    # Update existing cart
    items = cart.get("items", [])
    found = False
    
    for idx, cart_item in enumerate(items):
        if cart_item["product_id"] == item.product_id:
            # Increase quantity
            new_quantity = cart_item["quantity"] + item.quantity
            
            # Check stock
            if prod["quantity"] < new_quantity:
                raise HTTPException(400, f"Insufficient stock. Available: {prod['quantity']}, in cart: {cart_item['quantity']}")
            
            items[idx]["quantity"] = new_quantity
            found = True
            break
    
    if not found:
        # Add new item to cart
        items.append({
            "product_id": item.product_id,
            "quantity": item.quantity
        })
    
    await db.carts.update_one(
        {"_id": cart["_id"]},
        {"$set": {"items": items, "updated_at": now_iso()}}
    )
    
    return {
        "success": True,
        "message": f"Added {item.quantity} item(s) to cart",
        "action": "updated" if found else "added"
    }

@router.put("/update", response_model=dict, dependencies=[Depends(security)])
async def update_cart_item(item: CartItem, current_user: dict = Depends(get_current_user)):
    """
    Update quantity of an item in cart (set to specific quantity)
    
    **Requires:** Bearer token in Authorization header
    
    **Request Body:**
    ```json
    {
        "product_id": "674b1234567890abcdef1234",
        "quantity": 5
    }
    ```
    
    **Note:** Set quantity to 0 to remove item
    """
    if not ObjectId.is_valid(item.product_id):
        raise HTTPException(400, "Invalid product ID")
    
    user_id = current_user["_id"]
    cart = await db.carts.find_one({"user_id": user_id})
    
    if not cart:
        raise HTTPException(404, "Cart not found")
    
    items = cart.get("items", [])
    updated = False
    
    for idx, cart_item in enumerate(items):
        if cart_item["product_id"] == item.product_id:
            if item.quantity <= 0:
                # Remove item
                items.pop(idx)
            else:
                # Check stock
                prod = await db.products.find_one({"_id": ObjectId(item.product_id)})
                if prod and prod["quantity"] < item.quantity:
                    raise HTTPException(400, f"Insufficient stock. Available: {prod['quantity']}")
                
                # Update quantity
                items[idx]["quantity"] = item.quantity
            updated = True
            break
    
    if not updated:
        raise HTTPException(404, "Item not found in cart")
    
    await db.carts.update_one(
        {"_id": cart["_id"]},
        {"$set": {"items": items, "updated_at": now_iso()}}
    )
    
    return {
        "success": True,
        "message": "Cart updated successfully"
    }

@router.delete("/remove/{product_id}", response_model=dict, dependencies=[Depends(security)])
async def remove_from_cart(product_id: str, current_user: dict = Depends(get_current_user)):
    """
    Remove an item from cart
    
    **Requires:** Bearer token in Authorization header
    **Path Parameter:** product_id - The ID of the product to remove
    """
    if not ObjectId.is_valid(product_id):
        raise HTTPException(400, "Invalid product ID")
    
    user_id = current_user["_id"]
    cart = await db.carts.find_one({"user_id": user_id})
    
    if not cart:
        raise HTTPException(404, "Cart not found")
    
    original_count = len(cart.get("items", []))
    new_items = [it for it in cart.get("items", []) if it["product_id"] != product_id]
    
    if len(new_items) == original_count:
        raise HTTPException(404, "Item not found in cart")
    
    await db.carts.update_one(
        {"_id": cart["_id"]},
        {"$set": {"items": new_items, "updated_at": now_iso()}}
    )
    
    return {
        "success": True,
        "message": "Item removed from cart"
    }

@router.delete("/clear", response_model=dict, dependencies=[Depends(security)])
async def clear_cart(current_user: dict = Depends(get_current_user)):
    """
    Clear all items from cart
    
    **Requires:** Bearer token in Authorization header
    """
    user_id = current_user["_id"]
    cart = await db.carts.find_one({"user_id": user_id})
    
    if not cart:
        raise HTTPException(404, "Cart not found")
    
    await db.carts.update_one(
        {"_id": cart["_id"]},
        {"$set": {"items": [], "updated_at": now_iso()}}
    )
    
    return {
        "success": True,
        "message": "Cart cleared successfully"
    }