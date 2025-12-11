#!/usr/bin/env python
"""
Seed script for People's Food Platform database.
Inserts comprehensive sample data into peoples_food.db.

Usage: python seed.py

Populates:
  - 10 Users (1 admin, 2 chefs, 3 contributors, 4 customers)
  - 30 Recipes (20 approved, 5 submitted, 5 draft)
  - 30 Orders with ~100 order items
"""

from datetime import datetime, timedelta
from passlib.context import CryptContext
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import random

# Import models and database configuration
import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

try:
    # Try importing from modular structure first
    from config import SQLALCHEMY_DATABASE_URL
    from database import Base, engine, SessionLocal
    from models import DBUser, DBRecipe, DBOrder, DBOrderItem
except ImportError:
    # Fallback to main.py if modular structure not available
    from main import Base, DBUser, DBRecipe, DBOrder, DBOrderItem, SQLALCHEMY_DATABASE_URL
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def seed_database():
    """Insert comprehensive sample data into the database."""
    db = SessionLocal()
    try:
        # Create tables
        Base.metadata.create_all(bind=engine)
        print("✓ Database tables created/verified")

        # Check if data already exists
        user_count = db.query(DBUser).count()
        if user_count > 0:
            print(f"ℹ Database already has {user_count} users. Clearing for fresh seed...")
            db.query(DBOrderItem).delete()
            db.query(DBOrder).delete()
            db.query(DBRecipe).delete()
            db.query(DBUser).delete()
            db.commit()

        # ========== CREATE 10 USERS ==========
        users = [
            DBUser(email="admin@example.com", username="admin", full_name="Admin User",
                   password_hash=hash_password("admin123"), role="admin"),
            DBUser(email="chef1@example.com", username="chef_gordon", full_name="Gordon Chef",
                   password_hash=hash_password("chef123"), role="chef"),
            DBUser(email="chef2@example.com", username="chef_julia", full_name="Julia Chef",
                   password_hash=hash_password("chef123"), role="chef"),
            DBUser(email="contrib1@example.com", username="john_recipes", full_name="John Contributor",
                   password_hash=hash_password("contrib123"), role="contributor"),
            DBUser(email="contrib2@example.com", username="maria_kitchen", full_name="Maria Contributor",
                   password_hash=hash_password("contrib123"), role="contributor"),
            DBUser(email="contrib3@example.com", username="chef_michael", full_name="Michael Contributor",
                   password_hash=hash_password("contrib123"), role="contributor"),
            DBUser(email="customer1@example.com", username="alice_food", full_name="Alice Customer",
                   password_hash=hash_password("customer123"), role="customer"),
            DBUser(email="customer2@example.com", username="bob_eats", full_name="Bob Customer",
                   password_hash=hash_password("customer123"), role="customer"),
            DBUser(email="customer3@example.com", username="carol_dines", full_name="Carol Customer",
                   password_hash=hash_password("customer123"), role="customer"),
            DBUser(email="customer4@example.com", username="david_food", full_name="David Customer",
                   password_hash=hash_password("customer123"), role="customer"),
        ]
        db.add_all(users)
        db.commit()
        print(f"✓ Added 10 users (1 admin, 2 chefs, 3 contributors, 4 customers)")

        # ========== CREATE 30 RECIPES ==========
        recipe_data = [
            # 20 Approved recipes
            ("Classic Pasta Carbonara", "Authentic Italian pasta with creamy carbonara sauce", 12.99, "easy", 4, 2),
            ("Thai Green Curry", "Spicy and aromatic Thai green curry with chicken", 14.99, "medium", 4, 2),
            ("Grilled Salmon with Asparagus", "Healthy grilled salmon with seasonal asparagus", 16.99, "easy", 4, 2),
            ("Chocolate Lava Cake", "Decadent chocolate lava cake with molten center", 9.99, "hard", 4, 2),
            ("Beef Tacos al Pastor", "Delicious Mexican-style tacos with marinated beef", 11.99, "medium", 5, 1),
            ("Butter Chicken Tikka Masala", "Creamy Indian curry with tender chicken", 13.99, "medium", 5, 1),
            ("Vegetarian Buddha Bowl", "Healthy grain bowl with roasted vegetables", 10.99, "easy", 5, 2),
            ("Pad Thai Noodles", "Traditional Thai stir-fried rice noodles", 12.99, "medium", 4, 1),
            ("BBQ Ribs with Coleslaw", "Slow-cooked ribs with tangy barbecue sauce", 18.99, "medium", 6, 1),
            ("Mushroom Risotto", "Creamy arborio rice with wild mushrooms", 13.99, "medium", 6, 2),
            ("Korean Beef Bibimbap", "Mixed rice with marinated beef and vegetables", 14.99, "medium", 5, 1),
            ("Shrimp Scampi Pasta", "Garlic and white wine shrimp over linguine", 15.99, "easy", 5, 1),
            ("Miso Glazed Cod", "Japanese-inspired glazed white fish", 17.99, "easy", 6, 2),
            ("Lamb Shawarma", "Mediterranean spiced lamb wrap", 12.99, "medium", 4, 1),
            ("Eggplant Parmesan", "Baked Italian eggplant with cheese", 11.99, "medium", 5, 2),
            ("Teriyaki Chicken Stir Fry", "Quick Japanese-style chicken and vegetables", 13.99, "easy", 5, 1),
            ("Caprese Salad Skewers", "Fresh mozzarella, tomato, and basil skewers", 8.99, "easy", 6, 2),
            ("Seafood Paella", "Spanish rice with shrimp, mussels, and saffron", 19.99, "hard", 4, 1),
            ("Chicken Shawarma", "Middle Eastern spiced chicken in pita", 10.99, "medium", 5, 2),
            ("Fish Tacos", "Crispy fish with cabbage slaw and lime", 11.99, "medium", 4, 1),
            # 5 Submitted recipes
            ("Homemade Pizza Margherita", "Classic pizza with fresh mozzarella, tomato, basil", 12.99, "medium", 4, None),
            ("Vegetable Tempura", "Japanese-style battered and fried vegetables", 9.99, "easy", 5, None),
            ("Beef Wellington", "Tenderloin wrapped in mushrooms and pastry", 24.99, "hard", 4, None),
            ("Thai Basil Chicken", "Quick stir-fried chicken with fresh basil", 12.99, "medium", 5, None),
            ("Quinoa Stuffed Peppers", "Healthy vegetarian stuffed bell peppers", 10.99, "easy", 6, None),
            # 5 Draft recipes
            ("Truffle Risotto", "Luxurious risotto with black truffle oil", 22.99, "hard", 4, None),
            ("Spicy Ramen", "Authentic Japanese noodle soup with spice", 11.99, "medium", 5, None),
            ("Foie Gras", "French delicacy seared foie gras", 28.99, "hard", 6, None),
            ("Lobster Bisque", "Creamy French lobster soup", 16.99, "medium", 4, None),
            ("Molecular Gastronomy Platter", "Modern cuisine with edible spheres and foams", 25.99, "hard", 5, None),
        ]

        recipes = []
        for i, (title, desc, price, difficulty, contributor_id, chef_id) in enumerate(recipe_data):
            status = "approved" if i < 20 else ("submitted" if i < 25 else "draft")
            is_available = True if status == "approved" else False
            inventory = random.randint(20, 100) if status == "approved" else 0
            
            recipe = DBRecipe(
                title=title,
                description=desc,
                ingredients=f"Ingredient 1, Ingredient 2, Ingredient 3, Ingredient 4",
                instructions=f"1. Prepare ingredients. 2. Cook. 3. Season. 4. Serve.",
                prep_time_minutes=random.randint(10, 30),
                cook_time_minutes=random.randint(15, 60),
                servings=random.randint(2, 6),
                difficulty_level=difficulty,
                contributor_id=contributor_id,
                chef_id=chef_id,
                status=status,
                chef_notes="Great recipe!" if chef_id else None,
                meal_kit_price=price if status == "approved" else None,
                revenue_share_percentage=15.0,
                is_available=is_available,
                inventory_count=inventory,
            )
            recipes.append(recipe)

        db.add_all(recipes)
        db.commit()
        print(f"✓ Added 30 recipes (20 approved, 5 submitted, 5 draft)")

        # ========== CREATE 30 ORDERS WITH ~100 ORDER ITEMS ==========
        customer_ids = [7, 8, 9, 10]  # 4 customers
        approved_recipe_ids = [i for i in range(1, 21)]  # First 20 recipes are approved
        
        orders = []
        order_date = datetime.now() - timedelta(days=30)
        
        for order_num in range(1, 31):
            customer_id = random.choice(customer_ids)
            status = random.choice(["pending", "confirmed", "processing", "completed"])
            
            order = DBOrder(
                order_number=f"ORD-{order_date.strftime('%Y%m%d')}-{order_num:04d}",
                customer_id=customer_id,
                total_amount=0.0,  # Will calculate
                status=status,
                shipping_address=f"{random.randint(100, 999)} {random.choice(['Main', 'Oak', 'Elm', 'Pine'])} St, {random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix'])}, {random.choice(['NY', 'CA', 'IL', 'TX', 'AZ'])} {random.randint(10000, 99999)}",
            )
            orders.append(order)
            order_date += timedelta(hours=random.randint(2, 12))

        db.add_all(orders)
        db.commit()
        print(f"✓ Added 30 orders")

        # ========== CREATE ~100 ORDER ITEMS ==========
        order_items = []
        recipe_sales = {}  # Track sales per recipe
        
        for order in db.query(DBOrder).all():
            # Each order has 2-5 items
            num_items = random.randint(2, 5)
            order_total = 0.0
            
            selected_recipes = random.sample(approved_recipe_ids, num_items)
            
            for recipe_id in selected_recipes:
                recipe = db.query(DBRecipe).filter(DBRecipe.recipe_id == recipe_id).first()
                quantity = random.randint(1, 3)
                unit_price = recipe.meal_kit_price
                total_price = unit_price * quantity
                order_total += total_price
                
                order_item = DBOrderItem(
                    order_id=order.order_id,
                    recipe_id=recipe_id,
                    quantity=quantity,
                    unit_price=unit_price,
                    total_price=total_price,
                    recipe_title=recipe.title,
                )
                order_items.append(order_item)
                
                # Track for sales stats
                if recipe_id not in recipe_sales:
                    recipe_sales[recipe_id] = {"quantity": 0, "revenue": 0.0}
                recipe_sales[recipe_id]["quantity"] += quantity
                recipe_sales[recipe_id]["revenue"] += total_price
            
            # Update order total
            order.total_amount = order_total

        db.add_all(order_items)
        db.commit()
        print(f"✓ Added {len(order_items)} order items (~100)")

        # ========== UPDATE RECIPE SALES STATISTICS ==========
        for recipe_id, sales in recipe_sales.items():
            recipe = db.query(DBRecipe).filter(DBRecipe.recipe_id == recipe_id).first()
            if recipe:
                recipe.total_units_sold = sales["quantity"]
                recipe.total_revenue = sales["revenue"]
                recipe.inventory_count = max(0, recipe.inventory_count - sales["quantity"])

        db.commit()
        print("✓ Updated recipe sales statistics")

        # ========== PRINT SUMMARY ==========
        total_revenue = sum(o.total_amount for o in db.query(DBOrder).all())
        
        print("\n" + "=" * 80)
        print("✅ DATABASE SEEDING COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        print(f"\n📊 Summary:")
        print(f"  • Users: {db.query(DBUser).count()} (1 admin, 2 chefs, 3 contributors, 4 customers)")
        print(f"  • Recipes: {db.query(DBRecipe).count()} (20 approved, 5 submitted, 5 draft)")
        print(f"  • Orders: {db.query(DBOrder).count()}")
        print(f"  • Order Items: {len(order_items)}")
        print(f"  • Total Revenue: ${total_revenue:.2f}")
        
        print(f"\n🔑 Sample Credentials:")
        print(f"  • Admin:       admin / admin123")
        print(f"  • Chef:        chef_gordon / chef123")
        print(f"  • Contributor: john_recipes / contrib123")
        print(f"  • Customer:    alice_food / customer123")

    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
