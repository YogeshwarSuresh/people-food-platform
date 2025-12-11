"""
Pydantic schemas for request/response validation
"""
from typing import List, Optional
from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    """Schema for user registration"""
    email: EmailStr
    username: str
    full_name: str
    password: str
    role: str


class UserLogin(BaseModel):
    """Schema for user login"""
    username: str
    password: str


class UserResponse(BaseModel):
    """Schema for user response"""
    user_id: int
    email: str
    username: str
    full_name: str
    role: str
    
    class Config:
        from_attributes = True


class RecipeCreate(BaseModel):
    """Schema for creating a recipe"""
    title: str
    description: str
    ingredients: str
    instructions: str
    prep_time_minutes: int
    cook_time_minutes: int
    servings: int
    difficulty_level: str

    image_url: Optional[str] = None



class RecipeResponse(BaseModel):
    """Schema for recipe response"""
    recipe_id: int
    title: str
    description: str
    ingredients: str
    instructions: str
    prep_time_minutes: int
    cook_time_minutes: int
    servings: int
    difficulty_level: str
    status: str
    contributor_id: int
    chef_notes: Optional[str] = None
    meal_kit_price: Optional[float] = None
    is_available: bool
    inventory_count: int
    image_url: Optional[str] = None
    
    class Config:
        from_attributes = True


class RecipeReview(BaseModel):
    """Schema for chef review of recipes"""
    status: str
    chef_notes: Optional[str] = None
    meal_kit_price: Optional[float] = None
    inventory_count: Optional[int] = None


class OrderItemSchema(BaseModel):
    """Schema for order items"""
    recipe_id: int
    quantity: int


class OrderCreate(BaseModel):
    """Schema for creating an order"""
    shipping_address: str
    items: List[dict]


class OrderResponse(BaseModel):
    """Schema for order response"""
    order_id: int
    order_number: str
    total_amount: float
    status: str
    created_at: str
    payment_status: str = "unpaid"
    payment_method: Optional[str] = None
    
    class Config:
        from_attributes = True


class AnalyticsResponse(BaseModel):
    """Schema for admin analytics"""
    total_recipes: int
    approved_recipes: int
    pending_recipes: int
    total_orders: int
    total_revenue: float
    total_users: int


class ContributorEarningsResponse(BaseModel):
    """Schema for contributor earnings"""
    total_earnings: float
    recipe_earnings: List[dict]


class PaymentInitiate(BaseModel):
    """Schema for initiating payment"""
    order_id: int
    payment_method: str  # paypal_dummy, credit_card_dummy


class PaymentResponse(BaseModel):
    """Schema for payment response"""
    payment_id: int
    order_id: int
    amount: float
    status: str
    transaction_id: str
    created_at: str
    
    class Config:
        from_attributes = True


class PayPalCallbackSchema(BaseModel):
    """Schema for PayPal callback"""
    transaction_id: str
    order_id: int
    status: str  # completed, failed
    amount: float
