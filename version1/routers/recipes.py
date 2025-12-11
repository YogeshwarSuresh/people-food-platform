"""
Recipe routes
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_
from sqlalchemy.orm import Session

from database import get_db
from models import DBUser, DBRecipe
from schemas import RecipeCreate, RecipeResponse, RecipeReview
from security import get_current_user, require_role

router = APIRouter(prefix="/api/recipes", tags=["recipes"])


@router.post("/", response_model=RecipeResponse)
async def create_recipe(
    recipe: RecipeCreate,
    current_user: DBUser = Depends(require_role(["contributor"])),
    db: Session = Depends(get_db)
):
    """Create a new recipe (contributors only)"""
    db_recipe = DBRecipe(**recipe.dict(), contributor_id=current_user.user_id)
    db.add(db_recipe)
    db.commit()
    db.refresh(db_recipe)
    return db_recipe


@router.get("/", response_model=List[RecipeResponse])
async def get_recipes(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: DBUser = Depends(get_current_user)
):
    """Get recipes (filtered by role)"""
    query = db.query(DBRecipe)
    
    if current_user.role == "contributor":
        # Contributors see only their own recipes
        query = query.filter(DBRecipe.contributor_id == current_user.user_id)
    elif status:
        query = query.filter(DBRecipe.status == status)
    
    return query.all()


@router.get("/pending", response_model=List[RecipeResponse])
async def get_pending_recipes(
    current_user: DBUser = Depends(require_role(["chef"])),
    db: Session = Depends(get_db)
):
    """Get pending recipes for review (chefs only)"""
    return db.query(DBRecipe).filter(DBRecipe.status == "submitted").all()


@router.get("/available", response_model=List[RecipeResponse])
async def get_available_recipes(db: Session = Depends(get_db)):
    """Get all available recipes for purchase"""
    return db.query(DBRecipe).filter(
        and_(
            DBRecipe.status == "approved",
            DBRecipe.is_available == True
        )
    ).all()


@router.put("/{recipe_id}/submit")
async def submit_recipe(
    recipe_id: int,
    current_user: DBUser = Depends(require_role(["contributor"])),
    db: Session = Depends(get_db)
):
    """Submit recipe for review (contributors only)"""
    recipe = db.query(DBRecipe).filter(
        DBRecipe.recipe_id == recipe_id,
        DBRecipe.contributor_id == current_user.user_id
    ).first()
    
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    
    recipe.status = "submitted"
    db.commit()
    return {"message": "Recipe submitted for review"}


@router.put("/{recipe_id}/review", response_model=RecipeResponse)
async def review_recipe(
    recipe_id: int,
    review: RecipeReview,
    current_user: DBUser = Depends(require_role(["chef"])),
    db: Session = Depends(get_db)
):
    """Review and approve/reject recipe (chefs only)"""
    recipe = db.query(DBRecipe).filter(DBRecipe.recipe_id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    
    recipe.status = review.status
    recipe.chef_id = current_user.user_id
    recipe.chef_notes = review.chef_notes
    
    if review.status == "approved":
        recipe.meal_kit_price = review.meal_kit_price
        recipe.is_available = True
        recipe.inventory_count = review.inventory_count or 100
    
    db.commit()
    db.refresh(recipe)
    return recipe
