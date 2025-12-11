"""
Order routes
"""
import json
import uuid
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_
from sqlalchemy.orm import Session

from database import get_db
from models import DBUser, DBRecipe, DBOrder, DBOrderItem, DBPayment
from schemas import OrderCreate, OrderResponse
from security import get_current_user, require_role
from config import PAYPAL_CLIENT_ID
from paypal_client import create_order as paypal_create_order

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.post("/", response_model=dict)
async def create_order(
    order: OrderCreate,
    current_user: DBUser = Depends(require_role(["customer"])),
    db: Session = Depends(get_db)
):
    """Create a new order and initiate payment (customers only)"""
    total_amount = 0.0
    order_items = []
    
    for item in order.items:
        # Handle both dict and model objects
        recipe_id = item.get("recipe_id") if isinstance(item, dict) else item.recipe_id
        quantity = item.get("quantity") if isinstance(item, dict) else item.quantity
        
        recipe = db.query(DBRecipe).filter(
            and_(
                DBRecipe.recipe_id == recipe_id,
                DBRecipe.status == "approved",
                DBRecipe.is_available == True
            )
        ).first()
        
        if not recipe:
            raise HTTPException(
                status_code=400,
                detail=f"Recipe {recipe_id} not available"
            )
        
        if recipe.inventory_count < quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient inventory for {recipe.title}"
            )
        
        item_total = recipe.meal_kit_price * quantity
        total_amount += item_total
        
        order_items.append({
            "recipe_id": recipe.recipe_id,
            "quantity": quantity,
            "unit_price": recipe.meal_kit_price,
            "total_price": item_total,
            "recipe_title": recipe.title
        })
        
        # Update inventory and sales
        recipe.inventory_count -= quantity
        recipe.total_units_sold += quantity
        recipe.total_revenue += item_total
    
    # Create order
    import time
    order_number = f"ORD-{datetime.utcnow().strftime('%Y%m%d')}-{current_user.user_id:04d}-{int(time.time() * 1000) % 10000:04d}"
    db_order = DBOrder(
        order_number=order_number,
        customer_id=current_user.user_id,
        total_amount=total_amount,
        shipping_address=order.shipping_address,
        status="pending"
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    
    # Create order items
    for item in order_items:
        db_item = DBOrderItem(
            order_id=db_order.order_id,
            recipe_id=item["recipe_id"],
            quantity=item["quantity"],
            unit_price=item["unit_price"],
            total_price=item["total_price"],
            recipe_title=item["recipe_title"]
        )
        db.add(db_item)
    
    db.commit()
    
    # ========== AUTOMATICALLY INITIATE PAYMENT WITH REAL PAYPAL API ==========
    payment_url = None
    transaction_id = None
    gateway_response = None
    
    if PAYPAL_CLIENT_ID:
        try:
            # Create real PayPal order
            paypal_order = paypal_create_order(str(total_amount), "USD")
            transaction_id = paypal_order.get("id")
            
            # Find the approve link
            for link in paypal_order.get("links", []):
                if link.get("rel") == "approve":
                    payment_url = link.get("href")
                    break
            
            gateway_response = paypal_order
        except Exception as e:
            print(f"Error creating PayPal order: {e}")
            # Fallback to dummy URL for testing if API fails
            transaction_id = f"PAYPAL-{uuid.uuid4().hex[:12].upper()}"
            payment_url = f"https://sandbox.paypal.com/checkoutnow?token=EC-{uuid.uuid4().hex[:15]}"
            gateway_response = {"error": str(e), "fallback": True}
    else:
        # No PayPal credentials - dummy token for local testing
        transaction_id = f"PAYPAL-{uuid.uuid4().hex[:12].upper()}"
        payment_url = f"https://sandbox.paypal.com/checkoutnow?token=EC-{uuid.uuid4().hex[:15]}"
        gateway_response = {"mode": "dummy", "message": "Using fallback payment URL"}
    
    # Save payment to database
    db_payment = DBPayment(
        order_id=db_order.order_id,
        amount=total_amount,
        payment_method="paypal",
        transaction_id=transaction_id,
        status="pending",
        payment_gateway_response=json.dumps({
            "transaction_id": transaction_id,
            "order_id": db_order.order_id,
            "amount": total_amount,
            "status": "pending",
            "payment_url": payment_url,
            "gateway_response": gateway_response,
            "message": "Payment initiated. Please complete payment on PayPal."
        })
    )
    db.add(db_payment)
    
    # Update order payment status
    db_order.payment_status = "pending"
    db_order.payment_method = "paypal"
    
    db.commit()
    
    # Return order with payment information
    return {
        "order_id": db_order.order_id,
        "order_number": db_order.order_number,
        "total_amount": db_order.total_amount,
        "status": db_order.status,
        "payment_status": db_order.payment_status,
        "created_at": db_order.created_at,
        "payment": {
            "payment_id": db_payment.payment_id,
            "transaction_id": transaction_id,
            "payment_url": payment_url,
            "amount": total_amount,
            "payment_method": "paypal",
            "status": "pending",
            "message": "Please complete payment at the provided URL",
            "next_step": "Visit the payment_url to complete your PayPal payment"
        }
    }
@router.get("/", response_model=List[OrderResponse])
async def get_orders(
    current_user: DBUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get orders (filtered by role)"""
    query = db.query(DBOrder)
    
    if current_user.role == "customer":
        # Customers see only their own orders
        query = query.filter(DBOrder.customer_id == current_user.user_id)
    
    return query.all()
