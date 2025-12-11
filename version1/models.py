"""
Database models for People's Food Platform
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class DBUser(Base):
    """User model for authentication and roles"""
    __tablename__ = "users"
    
    user_id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    full_name = Column(String)
    password_hash = Column(String)
    role = Column(String)  # admin, chef, contributor, customer
    is_active = Column(Boolean, default=True)
    created_at = Column(String, default=datetime.utcnow().isoformat())
    
    recipes = relationship(
        "DBRecipe",
        foreign_keys="DBRecipe.contributor_id",
        back_populates="contributor"
    )


class DBRecipe(Base):
    """Recipe model for meal kits"""
    __tablename__ = "recipes"
    
    recipe_id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    ingredients = Column(Text)
    instructions = Column(Text)
    prep_time_minutes = Column(Integer)
    cook_time_minutes = Column(Integer)
    servings = Column(Integer)
    difficulty_level = Column(String)  # easy, medium, hard
    contributor_id = Column(Integer, ForeignKey("users.user_id"))
    chef_id = Column(Integer, ForeignKey("users.user_id"), nullable=True)
    status = Column(String, default="draft")  # draft, submitted, approved, rejected
    chef_notes = Column(Text, nullable=True)
    meal_kit_price = Column(Float, nullable=True)
    revenue_share_percentage = Column(Float, default=15.0)
    total_units_sold = Column(Integer, default=0)
    total_revenue = Column(Float, default=0.0)
    is_available = Column(Boolean, default=False)
    inventory_count = Column(Integer, default=0)
    image_url = Column(String, nullable=True)  # URL to recipe image
    created_at = Column(String, default=datetime.utcnow().isoformat())
    
    contributor = relationship("DBUser", foreign_keys=[contributor_id])


class DBOrder(Base):
    """Order model for customer purchases"""
    __tablename__ = "orders"
    
    order_id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, unique=True)
    customer_id = Column(Integer, ForeignKey("users.user_id"))
    total_amount = Column(Float)
    status = Column(String, default="pending")  # pending, confirmed, processing, completed
    shipping_address = Column(Text)
    payment_status = Column(String, default="unpaid")  # unpaid, pending, completed, failed
    payment_method = Column(String, nullable=True)  # paypal, credit_card, etc.
    paid_at = Column(String, nullable=True)
    created_at = Column(String, default=datetime.utcnow().isoformat())


class DBOrderItem(Base):
    """Order item model for items in an order"""
    __tablename__ = "order_items"
    
    order_item_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    recipe_id = Column(Integer, ForeignKey("recipes.recipe_id"))
    quantity = Column(Integer)
    unit_price = Column(Float)
    total_price = Column(Float)
    recipe_title = Column(String)


class DBPayment(Base):
    """Payment model for tracking transactions"""
    __tablename__ = "payments"
    
    payment_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"), unique=True)
    amount = Column(Float)
    payment_method = Column(String)  # paypal_dummy, credit_card_dummy, etc.
    transaction_id = Column(String, unique=True)  # External transaction ID from gateway
    status = Column(String, default="pending")  # pending, completed, failed, refunded
    payment_gateway_response = Column(Text, nullable=True)  # JSON response from gateway
    created_at = Column(String, default=datetime.utcnow().isoformat())
    completed_at = Column(String, nullable=True)
