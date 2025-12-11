#!/usr/bin/env python
"""
Quick utility to view and manage sample data in peoples_food.db.
Usage: python db_utils.py [command]

Commands:
  view_summary    - Display database summary (default)
  view_users      - List all users
  view_recipes    - List all recipes
  view_orders     - List all orders
  clear_orders    - Delete all orders and order items (caution!)
  add_recipe      - Add a new recipe (interactive)
"""

import sys
from main import SessionLocal, DBUser, DBRecipe, DBOrder, DBOrderItem
from passlib.context import CryptContext
from datetime import datetime

db = SessionLocal()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def view_summary():
    """Display database summary."""
    from collections import defaultdict
    
    print("\n" + "=" * 80)
    print("PEOPLES FOOD PLATFORM - DATABASE SUMMARY")
    print("=" * 80)
    
    users = db.query(DBUser).count()
    recipes = db.query(DBRecipe).count()
    orders = db.query(DBOrder).count()
    order_items = db.query(DBOrderItem).count()
    
    print(f"\n📊 DATABASE STATISTICS:")
    print(f"  • Users: {users}")
    print(f"  • Recipes: {recipes}")
    print(f"  • Orders: {orders}")
    print(f"  • Order Items: {order_items}")
    
    # Revenue
    all_items = db.query(DBOrderItem).all()
    total_revenue = sum(item.total_price for item in all_items)
    print(f"  • Total Revenue: ${total_revenue:.2f}")
    
    # Approved recipes available
    available = db.query(DBRecipe).filter(DBRecipe.is_available == True).count()
    print(f"  • Available Recipes: {available}")
    
    print("\n" + "=" * 80 + "\n")

def view_users():
    """List all users by role."""
    from collections import defaultdict
    
    users = db.query(DBUser).all()
    roles = defaultdict(list)
    for u in users:
        roles[u.role].append(u)
    
    print("\n📋 USERS:\n")
    for role in sorted(roles.keys()):
        print(f"{role.upper()}:")
        for user in roles[role]:
            print(f"  • {user.username:20} | {user.email:30} | Active: {user.is_active}")

def view_recipes():
    """List all recipes."""
    recipes = db.query(DBRecipe).all()
    
    print("\n🍳 RECIPES:\n")
    for recipe in recipes:
        status_icon = "✓" if recipe.is_available else "✗"
        print(f"{status_icon} {recipe.title:30} | Status: {recipe.status:10} | Price: ${recipe.meal_kit_price or 0:.2f}")
        print(f"   Inventory: {recipe.inventory_count} | Sold: {recipe.total_units_sold} | Revenue: ${recipe.total_revenue:.2f}")

def view_orders():
    """List all orders."""
    orders = db.query(DBOrder).all()
    
    print("\n📦 ORDERS:\n")
    for order in orders:
        customer = db.query(DBUser).filter(DBUser.user_id == order.customer_id).first()
        cust_name = customer.username if customer else "Unknown"
        print(f"{order.order_number} | Customer: {cust_name:20} | Amount: ${order.total_amount:.2f} | Status: {order.status}")
        
        # Show items in this order
        items = db.query(DBOrderItem).filter(DBOrderItem.order_id == order.order_id).all()
        for item in items:
            print(f"   └─ {item.recipe_title:30} x{item.quantity} @ ${item.unit_price:.2f}")

def clear_orders():
    """Delete all orders and order items."""
    confirm = input("\n⚠️  This will delete ALL orders and order items. Are you sure? (yes/no): ").lower()
    if confirm == "yes":
        db.query(DBOrderItem).delete()
        db.query(DBOrder).delete()
        db.commit()
        print("✓ All orders and order items deleted.")
    else:
        print("Cancelled.")

def add_recipe():
    """Interactive recipe creation."""
    print("\n📝 ADD NEW RECIPE:\n")
    
    # Get contributor
    contributors = db.query(DBUser).filter(DBUser.role == "contributor").all()
    if not contributors:
        print("❌ No contributors found. Cannot add recipe.")
        return
    
    print("Available contributors:")
    for i, contrib in enumerate(contributors[:5], 1):
        print(f"  {i}. {contrib.username}")
    
    try:
        choice = int(input("Select contributor (number): ")) - 1
        contributor_id = contributors[choice].user_id
    except (ValueError, IndexError):
        print("❌ Invalid selection.")
        return
    
    title = input("Recipe title: ").strip()
    description = input("Description: ").strip()
    ingredients = input("Ingredients (comma-separated): ").strip()
    instructions = input("Instructions: ").strip()
    prep_time = int(input("Prep time (minutes): "))
    cook_time = int(input("Cook time (minutes): "))
    servings = int(input("Servings: "))
    difficulty = input("Difficulty (easy/medium/hard): ").lower()
    
    recipe = DBRecipe(
        title=title,
        description=description,
        ingredients=ingredients,
        instructions=instructions,
        prep_time_minutes=prep_time,
        cook_time_minutes=cook_time,
        servings=servings,
        difficulty_level=difficulty,
        contributor_id=contributor_id,
        status="submitted",
    )
    
    db.add(recipe)
    db.commit()
    print(f"✓ Recipe '{title}' created and submitted for review.")

def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "view_summary"
    
    try:
        if command == "view_summary":
            view_summary()
        elif command == "view_users":
            view_users()
        elif command == "view_recipes":
            view_recipes()
        elif command == "view_orders":
            view_orders()
        elif command == "clear_orders":
            clear_orders()
        elif command == "add_recipe":
            add_recipe()
        else:
            print(f"Unknown command: {command}")
            print("Use: python db_utils.py [view_summary|view_users|view_recipes|view_orders|clear_orders|add_recipe]")
    finally:
        db.close()

if __name__ == "__main__":
    main()
