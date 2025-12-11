# Developer Guide — People's Food Platform

This comprehensive Developer Guide describes the architecture, database schema, API implementation, development workflow, and contribution guidelines for the People's Food Platform project.

## Project Overview

People's Food Platform is a FastAPI-based web application that connects food contributors, chefs, and customers in a meal kit marketplace. The platform enables contributors to create recipes, chefs to review and approve them with pricing, and customers to purchase and order meal kits via PayPal integration.

### Key Features
- User authentication with JWT tokens and role-based access control
- Recipe management (create, submit, review, approve, sell)
- Order management with inventory tracking
- PayPal payment integration with webhook support
- Admin analytics dashboard
- Contributor earnings tracking
- Image fetching via Spoonacular API
- Static frontend served by FastAPI

## Repository Structure

```
people-food-platform/
├── version1/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration and env variables
│   ├── database.py          # SQLAlchemy engine and session
│   ├── models.py            # ORM models (User, Recipe, Order, Payment, etc.)
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── security.py          # JWT auth, password hashing, role checking
│   ├── seed.py              # Database seeding with sample data
│   ├── paypal_client.py     # PayPal API integration
│   ├── routers/
│   │   ├── auth.py          # User registration, login, current user
│   │   ├── recipes.py       # Recipe CRUD, submission, review, approval
│   │   ├── orders.py        # Order creation, status tracking
│   │   ├── payments.py      # Payment initiation and processing
│   │   ├── admin.py         # Analytics, contributor earnings
│   │   └── images.py        # Image proxy and Spoonacular integration
│   ├── core/
│   └── static/
│       └── index.html       # Frontend (served at /)
├── requirements.txt         # Python dependencies
├── .env.example             # Example environment variables
├── USER_MANUAL.md           # User and API documentation
├── DEVELOPER_GUIDE.md       # This file
├── Procfile                 # Heroku deployment config
└── wsgi.py                  # WSGI entry point
```

## Database Schema

### Users Table (DBUser)
- `user_id` (PK): Unique user identifier
- `email` (unique): Email address
- `username` (unique): Login username
- `full_name`: Full name
- `password_hash`: Bcrypt hashed password
- `role`: User role (admin, chef, contributor, customer)
- `is_active`: Account activation status
- `created_at`: Account creation timestamp

**Roles:**
- `admin`: Platform administrators with full access
- `chef`: Food professionals who review and approve recipes
- `contributor`: Users who create and submit recipes
- `customer`: Users who purchase meal kits

### Recipes Table (DBRecipe)
- `recipe_id` (PK): Unique recipe identifier
- `title`: Recipe name
- `description`: Recipe description
- `ingredients`: Comma/newline-separated ingredient list
- `instructions`: Cooking instructions
- `prep_time_minutes`, `cook_time_minutes`: Time estimates
- `servings`: Number of servings
- `difficulty_level`: "easy", "medium", or "hard"
- `contributor_id` (FK): Creator of the recipe
- `chef_id` (FK): Chef who reviewed the recipe
- `status`: Draft → Submitted → Approved/Rejected
- `chef_notes`: Feedback from chef review
- `meal_kit_price`: Price set by chef for the meal kit
- `revenue_share_percentage`: Percentage of revenue to contributor (default 15%)
- `total_units_sold`: Cumulative sales count
- `total_revenue`: Cumulative revenue
- `is_available`: Available for purchase flag
- `inventory_count`: Quantity in stock
- `image_url`: URL to recipe image
- `created_at`: Recipe creation timestamp

### Orders Table (DBOrder)
- `order_id` (PK): Unique order identifier
- `order_number` (unique): Human-readable order number (format: ORD-YYYYMMDD-USER-TIMESTAMP)
- `customer_id` (FK): Customer who placed the order
- `total_amount`: Total order value
- `status`: "pending", "confirmed", "processing", "completed"
- `shipping_address`: Delivery address
- `payment_status`: "unpaid", "pending", "completed", "failed"
- `payment_method`: Payment gateway (e.g., "paypal")
- `paid_at`: Payment completion timestamp
- `created_at`: Order creation timestamp

### OrderItems Table (DBOrderItem)
- `order_item_id` (PK): Unique item identifier
- `order_id` (FK): Associated order
- `recipe_id` (FK): Associated recipe
- `quantity`: Quantity ordered
- `unit_price`: Price per unit at order time
- `total_price`: Quantity × unit_price
- `recipe_title`: Recipe title snapshot (for historical record)

### Payments Table (DBPayment)
- `payment_id` (PK): Unique payment identifier
- `order_id` (FK): Associated order (unique constraint)
- `amount`: Payment amount
- `payment_method`: Gateway used (e.g., "paypal")
- `transaction_id` (unique): External gateway transaction ID
- `status`: "pending", "completed", "failed", "refunded"
- `payment_gateway_response`: JSON response from payment gateway
- `created_at`: Payment creation timestamp
- `completed_at`: Payment completion timestamp

## Authentication & Security

### JWT Token Flow
1. User calls `POST /api/auth/login` with username and password
2. Server verifies credentials and generates JWT with `exp` claim (default 24 hours)
3. Client stores token and includes in `Authorization: Bearer <token>` header
4. Server decodes and validates token on each protected endpoint

### Password Security
- Passwords hashed with bcrypt (work factor 12) in `security.py`
- `hash_password()`: Hash a plaintext password
- `verify_password()`: Check plaintext against hash

### Role-Based Access Control (RBAC)
- `require_role(allowed_roles: List[str])` dependency enforces role authorization
- Applied to endpoint handlers to restrict access
- Raises `HTTPException(403)` if user lacks required role

### Key Security Functions (version1/security.py)
```
hash_password(password: str) -> str
verify_password(plain: str, hashed: str) -> bool
create_access_token(data: dict, expires_delta: timedelta = None) -> str
get_current_user(credentials: HTTPAuthorizationCredentials, db: Session) -> DBUser
require_role(allowed_roles: List[str]) -> Callable
```

## API Endpoints

### Authentication (version1/routers/auth.py)

**POST /api/auth/register**
- Register a new user
- Body: { email, username, full_name, password, role }
- Returns: UserResponse with user_id, email, username, role
- Errors: 400 if email/username already exists

**POST /api/auth/login**
- Authenticate user and receive JWT
- Body: { username, password }
- Returns: { access_token, token_type, user: {...} }
- Errors: 401 if credentials invalid

**GET /api/auth/me**
- Get current authenticated user profile
- Auth required: Yes
- Returns: UserResponse

### Recipes (version1/routers/recipes.py)

**POST /api/recipes**
- Create a new recipe (contributors only)
- Auth: Required (contributor role)
- Body: { title, description, ingredients, instructions, prep_time_minutes, cook_time_minutes, servings, difficulty_level, image_url }
- Returns: RecipeResponse

**GET /api/recipes**
- List recipes (role-based filtering)
- Contributors see only their own recipes
- Other roles see recipes matching optional status filter
- Query params: status (optional)
- Returns: List[RecipeResponse]

**GET /api/recipes/pending**
- Get recipes pending chef review (chefs only)
- Auth: Required (chef role)
- Returns: List[RecipeResponse] with status="submitted"

**GET /api/recipes/available**
- Get all approved recipes available for purchase (public)
- Auth: Not required
- Returns: List[RecipeResponse] with status="approved" and is_available=true

**PUT /api/recipes/{recipe_id}/submit**
- Submit recipe for chef review (contributors only)
- Changes status from "draft" to "submitted"
- Auth: Required (contributor role)
- Returns: { message: "Recipe submitted for review" }

**PUT /api/recipes/{recipe_id}/review**
- Approve or reject recipe with pricing (chefs only)
- Auth: Required (chef role)
- Body: { status, chef_notes, meal_kit_price, inventory_count }
- Returns: RecipeResponse with updated status and pricing

### Orders (version1/routers/orders.py)

**POST /api/orders**
- Create a new order and initiate payment (customers only)
- Auth: Required (customer role)
- Body: { shipping_address, items: [{ recipe_id, quantity }, ...] }
- Validation: Recipes must be approved, available, and have sufficient inventory
- Side effects: Decrements recipe inventory, increments sales count
- Auto-initiates PayPal payment if credentials configured
- Returns: { order_id, order_number, total_amount, payment_url, transaction_id }
- Errors: 400 if recipe unavailable or inventory insufficient, 404 if recipe not found

**GET /api/orders/{order_id}**
- Get order details
- Auth: Required (customer or admin)
- Returns: OrderResponse
- Errors: 403 if not order owner or admin

**GET /api/orders**
- List user's orders (customers) or all orders (admins)
- Auth: Required
- Returns: List[OrderResponse]

### Payments (version1/routers/payments.py)

**POST /api/payments/initiate**
- Manually initiate payment for an order (fallback if auto-init failed)
- Auth: Required
- Body: { order_id, payment_method }
- Returns: { transaction_id, payment_url, status }
- Validates order not already paid

**POST /api/payments/webhook**
- PayPal webhook endpoint for payment completion/failure notifications
- Auth: Signature verification (PayPal IPN)
- Processes payment status updates
- Updates order.payment_status and DBPayment.status

### Admin (version1/routers/admin.py)

**GET /api/admin/analytics**
- Get platform-wide analytics (admins only)
- Auth: Required (admin role)
- Returns: AnalyticsResponse
  - total_recipes, approved_recipes, pending_recipes
  - total_orders, total_revenue, total_users

**GET /api/admin/contributor/earnings**
- Get earnings for current contributor (contributors only)
- Auth: Required (contributor role)
- Returns: ContributorEarningsResponse
  - total_earnings (sum of revenue_share across all approved recipes)
  - recipe_earnings: List of per-recipe earnings breakdown

### Images (version1/routers/images.py)

**GET /api/images/recipe/{recipe_name}**
- Fetch recipe image from Spoonacular API by name
- Auth: Not required
- Caches results to avoid repeated API calls
- Returns: { image_url } or fallback placeholder

## Configuration (version1/config.py)

**Database:**
- `SQLALCHEMY_DATABASE_URL = "sqlite:///./peoples_food.db"`
- Change to PostgreSQL for production: `postgresql://user:pass@host/dbname`

**Security:**
- `SECRET_KEY = "your-secret-key-change-in-production"` — JWT secret (env override via SECRET_KEY env var)
- `ALGORITHM = "HS256"` — JWT algorithm

**API:**
- `API_TITLE = "People's Food API"`
- `API_VERSION = "1.0.0"`

**PayPal:**
- `PAYPAL_CLIENT_ID` — from PayPal app (env var)
- `PAYPAL_CLIENT_SECRET` — from PayPal app (env var)
- `PAYPAL_MODE = "sandbox"` or `"live"` (env var)
- `PAYPAL_WEBHOOK_ID` — for webhook verification (env var)

## Local Development Setup

### Prerequisites
- Python 3.9+ (3.10+ recommended)
- Git
- Virtual environment support (`python -m venv` or `virtualenv`)

### Step-by-Step Setup

1. Clone the repository:
```bash
git clone https://github.com/YogeshwarSuresh/people-food-platform.git
cd people-food-platform
```

2. Create and activate a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate  # macOS/Linux
# or on Windows:
# .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file from `.env.example`:
```bash
cp .env.example .env
```

5. Edit `.env` and set required values:
```
SECRET_KEY=your-secret-key-here
PAYPAL_CLIENT_ID=your-client-id
PAYPAL_CLIENT_SECRET=your-secret
PAYPAL_MODE=sandbox
PAYPAL_WEBHOOK_ID=your-webhook-id
```

6. Run the development server:
```bash
uvicorn version1.main:app --reload --host 0.0.0.0 --port 8000
```

7. Access the application:
- API: http://localhost:8000/docs (Swagger UI)
- Frontend: http://localhost:8000/ (if index.html exists)

8. Seed sample data (optional):
```bash
curl -X POST http://localhost:8000/api/admin/seed-database
```

## Adding New Features

### Example: Creating a New Router

1. Create file `version1/routers/newfeature.py`:
```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from security import get_current_user

router = APIRouter(prefix="/api/newfeature", tags=["newfeature"])

@router.post("/")
async def create_item(data: dict, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    # Implementation
    return {"status": "success"}
```

2. Add schemas to `version1/schemas.py`:
```python
from pydantic import BaseModel

class ItemCreate(BaseModel):
    # Fields
    pass
```

3. Add models to `version1/models.py`:
```python
from database import Base

class DBItem(Base):
    __tablename__ = "items"
    # Columns
```

4. Include router in `version1/main.py`:
```python
from routers import newfeature
app.include_router(newfeature.router)
```

## Database Migrations

### Current Approach (Development)
- `Base.metadata.create_all(bind=engine)` in `version1/main.py` auto-creates tables on startup
- Suitable for development and prototyping

### Production Approach (Recommended)
Use Alembic for versioned migrations:

1. Install Alembic:
```bash
pip install alembic
```

2. Initialize Alembic:
```bash
alembic init alembic
```

3. Configure `alembic/env.py` to use your models and database URL

4. Create migration:
```bash
alembic revision --autogenerate -m "Add new table"
```

5. Apply migration:
```bash
alembic upgrade head
```

## PayPal Integration

### Sandbox Testing

1. Create PayPal Developer account at https://developer.paypal.com
2. Create Sandbox app and get Client ID and Secret
3. Set environment variables:
```bash
export PAYPAL_CLIENT_ID=your-sandbox-client-id
export PAYPAL_CLIENT_SECRET=your-sandbox-secret
export PAYPAL_MODE=sandbox
```

4. Test payment flow:
- Create order: `POST /api/orders`
- Receive payment URL
- Complete payment in sandbox (use test buyer account)

### Webhook Configuration

1. In PayPal developer dashboard:
   - Create webhook URL: `https://your-domain/api/payments/webhook`
   - Subscribe to events: CHECKOUT.ORDER.COMPLETED, CHECKOUT.ORDER.DENIED
   - Copy Webhook ID to environment variable `PAYPAL_WEBHOOK_ID`

2. PayPal will POST to your webhook on payment events
3. Your app validates signature and updates order status

## Testing

### Manual Testing with cURL

Register user:
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser","full_name":"Test User","password":"password123","role":"customer"}'
```

Login:
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"password123"}'
```

### Unit Testing with pytest

Create `tests/test_auth.py`:
```python
import pytest
from fastapi.testclient import TestClient
from version1.main import app

client = TestClient(app)

def test_register():
    response = client.post("/api/auth/register", json={
        "email": "test@test.com",
        "username": "testuser",
        "full_name": "Test",
        "password": "pass123",
        "role": "customer"
    })
    assert response.status_code == 200
```

Run tests:
```bash
pytest tests/ -v
```

## Deployment

### Heroku

The repo includes `Procfile` and `runtime.txt` for Heroku deployment:

1. Set environment variables:
```bash
heroku config:set SECRET_KEY=your-secret-key
heroku config:set PAYPAL_CLIENT_ID=your-id
heroku config:set PAYPAL_CLIENT_SECRET=your-secret
```

2. Add production database (Heroku Postgres):
```bash
heroku addons:create heroku-postgresql:hobby-dev
```

3. Update `SQLALCHEMY_DATABASE_URL` to read from `DATABASE_URL` env var

4. Deploy:
```bash
git push heroku main
```

## Debugging Tips

- **Enable debug logging:** Add `logging.basicConfig(level=logging.DEBUG)` in `version1/main.py`
- **Database debugging:** Use `db.query().statement.compile()` to see SQL
- **Payment debugging:** Check `DBPayment.payment_gateway_response` for raw gateway responses
- **JWT debugging:** Decode tokens at https://jwt.io
- **Static files:** Verify `STATIC_DIR` path and file permissions

## Code Style & Best Practices

- Follow PEP 8 (use `black` and `ruff` for formatting/linting)
- Use type hints in function signatures
- Document complex functions with docstrings
- Validate input with Pydantic models
- Use SQLAlchemy relationships for joins
- Cache expensive external API calls
- Log errors and important events

## Troubleshooting

### Import Errors
- Ensure `version1/` is in Python path or run from repo root
- Install all dependencies: `pip install -r requirements.txt`

### Database Locked
- SQLite has limited concurrent write support
- Use PostgreSQL for production
- Close all connections before operations

### Static Files Not Serving
- Verify `version1/static/index.html` exists
- Check `STATIC_DIR` in `version1/config.py`
- Ensure FastAPI mount is before routes

### PayPal API Errors
- Verify credentials in environment variables
- Check `PAYPAL_MODE` matches credentials (sandbox/live)
- Review `DBPayment.payment_gateway_response` for error details

## Contributing

1. Create a feature branch: `git checkout -b feature/my-feature`
2. Make changes following code style guidelines
3. Add tests for new functionality
4. Run tests locally: `pytest tests/ -v`
5. Commit with descriptive messages: `git commit -m "Add feature X"`
6. Push to fork: `git push origin feature/my-feature`
7. Create Pull Request with detailed description

## Additional Resources

- FastAPI Documentation: https://fastapi.tiangolo.com/
- SQLAlchemy ORM: https://docs.sqlalchemy.org/
- Pydantic: https://docs.pydantic.dev/
- PayPal API: https://developer.paypal.com/docs/
- JWT: https://pyjwt.readthedocs.io/

## Questions?

Open an issue on the GitHub repository or contact the maintainers.
