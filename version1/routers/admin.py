"""
Admin analytics routes
"""
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models import DBUser, DBRecipe, DBOrder
from security import require_role
from schemas import AnalyticsResponse, ContributorEarningsResponse

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(
    current_user: DBUser = Depends(require_role(["admin"])),
    db: Session = Depends(get_db)
):
    """Get platform analytics (admin only)"""
    total_recipes = db.query(DBRecipe).count()
    approved_recipes = db.query(DBRecipe).filter(DBRecipe.status == "approved").count()
    pending_recipes = db.query(DBRecipe).filter(DBRecipe.status == "submitted").count()
    total_orders = db.query(DBOrder).count()
    total_revenue = db.query(func.sum(DBOrder.total_amount)).scalar() or 0
    total_users = db.query(DBUser).count()
    
    return {
        "total_recipes": total_recipes,
        "approved_recipes": approved_recipes,
        "pending_recipes": pending_recipes,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "total_users": total_users
    }


@router.get("/contributor/earnings", response_model=ContributorEarningsResponse)
async def get_contributor_earnings(
    current_user: DBUser = Depends(require_role(["contributor"])),
    db: Session = Depends(get_db)
):
    """Get contributor earnings (contributors only)"""
    recipes = db.query(DBRecipe).filter(
        DBRecipe.contributor_id == current_user.user_id,
        DBRecipe.status == "approved"
    ).all()
    
    total_earnings = sum(
        recipe.total_revenue * (recipe.revenue_share_percentage / 100)
        for recipe in recipes
    )
    
    recipe_earnings = [
        {
            "recipe_id": recipe.recipe_id,
            "title": recipe.title,
            "total_sales": recipe.total_units_sold,
            "total_revenue": recipe.total_revenue,
            "earnings": recipe.total_revenue * (recipe.revenue_share_percentage / 100),
            "share_percentage": recipe.revenue_share_percentage
        }
        for recipe in recipes
    ]
    
    return {
        "total_earnings": total_earnings,
        "recipe_earnings": recipe_earnings
    }
