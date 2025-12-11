"""
Payment processing router with dummy PayPal gateway
"""
import uuid
import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from database import get_db
from models import DBOrder, DBPayment
from schemas import PaymentInitiate, PaymentResponse, PayPalCallbackSchema
from config import PAYPAL_CLIENT_ID, PAYPAL_WEBHOOK_ID
from paypal_client import create_order, capture_order, verify_webhook_signature
from security import get_current_user

router = APIRouter(prefix="/api/payments", tags=["payments"])


class DummyPayPalGateway:
    """Dummy PayPal payment gateway for demo purposes"""
    
    @staticmethod
    def create_payment(order_id: int, amount: float, payment_method: str) -> dict:
        """Simulate PayPal payment creation"""
        transaction_id = f"PAYPAL-{uuid.uuid4().hex[:12].upper()}"
        
        # Simulate payment response
        response = {
            "transaction_id": transaction_id,
            "order_id": order_id,
            "amount": amount,
            "status": "pending",
            "payment_url": f"https://sandbox.paypal.com/checkoutnow?token=EC-{uuid.uuid4().hex[:15]}",
            "message": "Payment initiated. Please complete payment on PayPal.",
            "timestamp": datetime.utcnow().isoformat()
        }
        return response
    
    @staticmethod
    def process_payment(transaction_id: str, status: str) -> dict:
        """Simulate PayPal payment processing/callback"""
        return {
            "transaction_id": transaction_id,
            "status": status,
            "processed_at": datetime.utcnow().isoformat(),
            "message": f"Payment {status} successfully"
        }


@router.post("/initiate", response_model=dict)
async def initiate_payment(
    payment: PaymentInitiate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Initiate a payment for an order using dummy PayPal gateway"""
    
    # Get order
    order = db.query(DBOrder).filter(DBOrder.order_id == payment.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Verify order belongs to current user (customer)
    if order.customer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    # Check if already paid
    if order.payment_status == "completed":
        raise HTTPException(status_code=400, detail="Order already paid")
    
    # Check if payment already pending
    existing_payment = db.query(DBPayment).filter(
        DBPayment.order_id == payment.order_id,
        DBPayment.status.in_(["pending", "completed"])
    ).first()
    if existing_payment:
        raise HTTPException(status_code=400, detail="Payment already in process")
    
    # Create dummy payment
    gateway = DummyPayPalGateway()
    payment_response = gateway.create_payment(
        order_id=payment.order_id,
        amount=order.total_amount,
        payment_method=payment.payment_method
    )
    
    # Save payment to database
    db_payment = DBPayment(
        order_id=payment.order_id,
        amount=order.total_amount,
        payment_method=payment.payment_method,
        transaction_id=payment_response["transaction_id"],
        status="pending",
        payment_gateway_response=json.dumps(payment_response)
    )
    db.add(db_payment)
    
    # Update order payment status
    order.payment_status = "pending"
    order.payment_method = payment.payment_method
    
    db.commit()
    
    return {
        "success": True,
        "payment_id": db_payment.payment_id,
        "transaction_id": payment_response["transaction_id"],
        "payment_url": payment_response.get("payment_url"),
        "amount": order.total_amount,
        "message": payment_response["message"],
        "next_step": "Please visit the payment_url to complete payment"
    }



@router.post("/paypal/capture")
async def paypal_capture(order_id: int = Query(...), current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Capture a PayPal order after buyer approval. Pass PayPal order id as query param 'order_id' or use stored transaction_id."""
    if not PAYPAL_CLIENT_ID:
        raise HTTPException(status_code=400, detail="PayPal is not configured on this server")

    # Find payment record by our order id
    db_payment = db.query(DBPayment).filter(DBPayment.order_id == order_id).first()
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment record not found for order")

    paypal_order_id = db_payment.transaction_id
    if not paypal_order_id:
        raise HTTPException(status_code=400, detail="No PayPal order id associated with this payment")

    try:
        capture_resp = capture_order(paypal_order_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PayPal capture failed: {e}")

    # Update payment/order based on capture result
    db_payment.status = "completed"
    db_payment.payment_gateway_response = json.dumps(capture_resp)
    db_payment.completed_at = datetime.utcnow().isoformat()

    order = db.query(DBOrder).filter(DBOrder.order_id == db_payment.order_id).first()
    if order:
        order.payment_status = "completed"
        order.paid_at = datetime.utcnow().isoformat()
        order.status = "confirmed"

    db.commit()

    return {"success": True, "capture": capture_resp}



@router.post("/paypal/webhook")
async def paypal_webhook(request: Request, db: Session = Depends(get_db)):
    """Endpoint to receive PayPal webhooks. Verifies signature then processes event."""
    if not PAYPAL_CLIENT_ID:
        raise HTTPException(status_code=400, detail="PayPal is not configured on this server")

    body = await request.json()
    headers = request.headers

    transmission_id = headers.get("PAYPAL-TRANSMISSION-ID")
    transmission_time = headers.get("PAYPAL-TRANSMISSION-TIME")
    cert_url = headers.get("PAYPAL-CERT-URL")
    auth_algo = headers.get("PAYPAL-AUTH-ALGO")
    transmission_sig = headers.get("PAYPAL-TRANSMISSION-SIG")

    try:
        verification = verify_webhook_signature(
            transmission_id, transmission_time, cert_url, auth_algo, transmission_sig, PAYPAL_WEBHOOK_ID, body
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Webhook verification failed: {e}")

    if verification.get("verification_status") != "SUCCESS":
        raise HTTPException(status_code=400, detail="Invalid webhook signature")

    event_type = body.get("event_type")
    resource = body.get("resource", {})

    # Handle capture completed
    if event_type == "PAYMENT.CAPTURE.COMPLETED":
        # resource contains capture info; find order by reference or by id
        capture_id = resource.get("id")
        # Try to find payment by transaction_id == capture_id or by order id
        db_payment = db.query(DBPayment).filter(DBPayment.transaction_id == capture_id).first()
        if not db_payment:
            # Sometimes resource links to order id
            parent_order = resource.get("supplementary_data", {}).get("related_ids", {}).get("order_id")
            db_payment = None
            if parent_order:
                db_payment = db.query(DBPayment).filter(DBPayment.transaction_id == parent_order).first()

        if db_payment:
            db_payment.status = "completed"
            db_payment.completed_at = datetime.utcnow().isoformat()
            db_payment.payment_gateway_response = json.dumps(resource)
            order = db.query(DBOrder).filter(DBOrder.order_id == db_payment.order_id).first()
            if order:
                order.payment_status = "completed"
                order.paid_at = datetime.utcnow().isoformat()
                order.status = "confirmed"
            db.commit()

    # Return 200 to acknowledge
    return {"success": True, "event_type": event_type}


@router.post("/callback")
async def payment_callback(
    callback_data: PayPalCallbackSchema,
    db: Session = Depends(get_db)
):
    """Handle PayPal payment callback (webhook)"""
    
    # Find payment by transaction ID
    db_payment = db.query(DBPayment).filter(
        DBPayment.transaction_id == callback_data.transaction_id
    ).first()
    
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    # Update payment status
    db_payment.status = callback_data.status
    if callback_data.status == "completed":
        db_payment.completed_at = datetime.utcnow().isoformat()
    
    db_payment.payment_gateway_response = json.dumps({
        "status": callback_data.status,
        "amount": callback_data.amount,
        "timestamp": datetime.utcnow().isoformat()
    })
    
    # Update order payment status
    order = db.query(DBOrder).filter(DBOrder.order_id == db_payment.order_id).first()
    if order:
        order.payment_status = callback_data.status
        if callback_data.status == "completed":
            order.paid_at = datetime.utcnow().isoformat()
            order.status = "confirmed"  # Mark order as confirmed after payment
    
    db.commit()
    
    return {
        "success": True,
        "message": f"Payment {callback_data.status} successfully",
        "transaction_id": callback_data.transaction_id,
        "order_id": db_payment.order_id
    }


@router.get("/status/{order_id}")
async def get_payment_status(
    order_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get payment status for an order"""
    
    # Get order
    order = db.query(DBOrder).filter(DBOrder.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Verify access
    if order.customer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    # Get payment info
    payment = db.query(DBPayment).filter(DBPayment.order_id == order_id).first()
    
    if not payment:
        return {
            "order_id": order_id,
            "payment_status": "unpaid",
            "payment_method": None,
            "message": "No payment initiated for this order"
        }
    
    return {
        "payment_id": payment.payment_id,
        "order_id": payment.order_id,
        "amount": payment.amount,
        "payment_method": payment.payment_method,
        "status": payment.status,
        "transaction_id": payment.transaction_id,
        "created_at": payment.created_at,
        "completed_at": payment.completed_at
    }


@router.post("/simulate")
async def simulate_payment(
    transaction_id: str = Query(...),
    status: str = Query(..., description="completed or failed"),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Simulate PayPal payment completion (for testing)
    Only for development/testing
    """
    
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can simulate payments")
    
    if status not in ["completed", "failed"]:
        raise HTTPException(status_code=400, detail="Status must be 'completed' or 'failed'")
    
    # Find payment
    db_payment = db.query(DBPayment).filter(
        DBPayment.transaction_id == transaction_id
    ).first()
    
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    # Simulate callback
    gateway = DummyPayPalGateway()
    gateway_response = gateway.process_payment(transaction_id, status)
    
    # Update payment
    db_payment.status = status
    if status == "completed":
        db_payment.completed_at = datetime.utcnow().isoformat()
    
    # Update order
    order = db.query(DBOrder).filter(DBOrder.order_id == db_payment.order_id).first()
    if order:
        order.payment_status = status
        if status == "completed":
            order.paid_at = datetime.utcnow().isoformat()
            order.status = "confirmed"
    
    db.commit()
    
    return {
        "success": True,
        "message": f"Payment simulated as {status}",
        "transaction_id": transaction_id,
        "order_id": db_payment.order_id,
        "payment_status": db_payment.status
    }


@router.get("/list")
async def list_payments(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all payments (admin only) or user's payments (customer)"""
    
    if current_user.role == "admin":
        # Admin sees all payments
        payments = db.query(DBPayment).all()
    else:
        # Customer sees only their payments
        user_orders = db.query(DBOrder).filter(DBOrder.customer_id == current_user.user_id).all()
        order_ids = [o.order_id for o in user_orders]
        payments = db.query(DBPayment).filter(DBPayment.order_id.in_(order_ids)).all()
    
    return [
        {
            "payment_id": p.payment_id,
            "order_id": p.order_id,
            "amount": p.amount,
            "payment_method": p.payment_method,
            "status": p.status,
            "transaction_id": p.transaction_id,
            "created_at": p.created_at,
            "completed_at": p.completed_at
        } for p in payments
    ]
