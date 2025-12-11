# People's Food Platform — Comprehensive User Manual

This manual provides detailed instructions for users of the People's Food Platform, including setup, navigation, API usage, and common workflows.

## Table of Contents
1. Getting Started
2. User Roles and Permissions
3. Installation and Setup
4. Authentication
5. User Workflows by Role
6. Complete API Reference
7. Examples and Tutorials
8. Troubleshooting

## 1. Getting Started

### What is People's Food Platform?

People's Food Platform is an online marketplace that connects:
- **Contributors**: Users who create and submit meal kit recipes
- **Chefs**: Professionals who review recipes, set pricing, and manage inventory
- **Customers**: Users who purchase and order meal kits
- **Admins**: Platform operators who monitor analytics and manage operations

### Key Concepts

**Recipe**: A meal kit description including ingredients, instructions, prep time, servings, and difficulty level. Recipes go through a workflow: Draft → Submitted → Approved → Available for Purchase.

**Meal Kit**: An approved recipe with pricing set by a chef. Available for customers to purchase.

**Order**: A customer's purchase of one or more meal kits, including delivery address and payment.

**Payment**: A transaction processing the payment for an order via PayPal.

**Earnings**: Revenue shared with contributors based on sales of their recipes (default 15% share).

## 2. User Roles and Permissions

### Customer Role
- Register and login
- View available meal kits
- Create and manage orders
- Make payments via PayPal
- View order history and status

### Contributor Role
- All customer permissions
- Create new recipes
- Submit recipes for chef review
- View own recipes and their status
- View earnings from approved recipes

### Chef Role
- All customer permissions
- View recipes submitted for review
- Review and approve/reject recipes
- Set meal kit pricing and inventory
- Provide feedback on recipes

### Admin Role
- All permissions for all users
- View platform analytics (total recipes, orders, revenue, users)
- Monitor contributor earnings
- Seed database with test data

## 3. Installation and Setup

### System Requirements
- Python 3.9 or higher
- 100 MB free disk space (more for database growth)
- Internet connection for PayPal integration
- Modern web browser for frontend

### Installation Steps

**Step 1: Clone the Repository**
```bash
git clone https://github.com/YogeshwarSuresh/people-food-platform.git
cd people-food-platform
```

**Step 2: Create Virtual Environment**
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

**Step 3: Install Dependencies**
```bash
pip install -r requirements.txt
```

**Step 4: Configure Environment**
```bash
cp .env.example .env
```

Edit `.env` and set:
```
SECRET_KEY=your-secure-secret-key-here
PAYPAL_CLIENT_ID=your-paypal-client-id
PAYPAL_CLIENT_SECRET=your-paypal-secret
PAYPAL_MODE=sandbox
PAYPAL_WEBHOOK_ID=your-webhook-id
```

**Step 5: Start the Server**
```bash
uvicorn version1.main:app --reload --host 0.0.0.0 --port 8000
```

**Step 6: Access the Application**
- Frontend: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/api/health

**Step 7: Seed Sample Data (Optional)**
```bash
curl -X POST http://localhost:8000/api/admin/seed-database
```

## 4. Authentication

### Registration

Register a new account:
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "myusername",
    "full_name": "John Doe",
    "password": "secure_password_123",
    "role": "customer"
  }'
```

Response:
```json
{
  "user_id": 1,
  "email": "user@example.com",
  "username": "myusername",
  "full_name": "John Doe",
  "role": "customer"
}
```

**Role Options**: "customer", "contributor", "chef", "admin"

### Login

Obtain authentication token:
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "myusername",
    "password": "secure_password_123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "user_id": 1,
    "username": "myusername",
    "full_name": "John Doe",
    "role": "customer",
    "email": "user@example.com"
  }
}
```

**Store the `access_token` for use in subsequent requests.**

### Using Authentication Token

Include token in Authorization header for protected endpoints:
```bash
curl -X GET http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

## 5. User Workflows by Role

### Customer Workflow

#### 1. Browse Available Meal Kits
```bash
curl -X GET http://localhost:8000/api/recipes/available
```

Response: List of all approved recipes available for purchase with pricing and inventory.

#### 2. Create an Order
```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "123 Main St, New York, NY 10001",
    "items": [
      {
        "recipe_id": 1,
        "quantity": 2
      },
      {
        "recipe_id": 3,
        "quantity": 1
      }
    ]
  }'
```

Response:
```json
{
  "order_id": 10,
  "order_number": "ORD-20251211-0001-1234",
  "total_amount": 89.97,
  "status": "pending",
  "payment_url": "https://sandbox.paypal.com/checkoutnow?token=EC-...",
  "transaction_id": "PAYPAL-ABC123DEF456"
}
```

#### 3. Complete Payment
- Visit the `payment_url` provided in order response
- Use PayPal sandbox account to complete payment (test credentials provided)
- PayPal redirects back to application after payment

#### 4. Track Order Status
```bash
curl -X GET http://localhost:8000/api/orders/10 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response includes current order status, items, and payment status.

#### 5. View Order History
```bash
curl -X GET http://localhost:8000/api/orders \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Contributor Workflow

#### 1. Create a Recipe
```bash
curl -X POST http://localhost:8000/api/recipes \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Homemade Pasta Carbonara",
    "description": "Authentic Italian pasta with creamy sauce",
    "ingredients": "400g pasta, 200g pancetta, 4 eggs, 100g parmesan, salt, pepper",
    "instructions": "1. Cook pasta\n2. Fry pancetta\n3. Mix eggs and cheese\n4. Combine and serve",
    "prep_time_minutes": 10,
    "cook_time_minutes": 20,
    "servings": 4,
    "difficulty_level": "medium",
    "image_url": "https://example.com/image.jpg"
  }'
```

Response:
```json
{
  "recipe_id": 5,
  "title": "Homemade Pasta Carbonara",
  "status": "draft",
  "contributor_id": 2,
  "is_available": false,
  "inventory_count": 0,
  "created_at": "2025-12-11T10:30:00"
}
```

#### 2. Submit Recipe for Review
```bash
curl -X PUT http://localhost:8000/api/recipes/5/submit \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response: `{ "message": "Recipe submitted for review" }`

**Recipe status changes from "draft" to "submitted"**

#### 3. Monitor Review Status
```bash
curl -X GET http://localhost:8000/api/recipes \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Shows all contributor's recipes with their statuses.

#### 4. View Earnings
```bash
curl -X GET http://localhost:8000/api/admin/contributor/earnings \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response:
```json
{
  "total_earnings": 450.50,
  "recipe_earnings": [
    {
      "recipe_id": 1,
      "title": "Pasta Carbonara",
      "total_sales": 30,
      "total_revenue": 600.00,
      "earnings": 90.00,
      "share_percentage": 15.0
    },
    {
      "recipe_id": 5,
      "title": "Homemade Pasta Carbonara",
      "total_sales": 24,
      "total_revenue": 2400.00,
      "earnings": 360.50,
      "share_percentage": 15.0
    }
  ]
}
```

### Chef Workflow

#### 1. View Recipes Pending Review
```bash
curl -X GET http://localhost:8000/api/recipes/pending \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response: List of recipes with status="submitted" waiting for chef review.

#### 2. Approve Recipe
```bash
curl -X PUT http://localhost:8000/api/recipes/5/review \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "approved",
    "chef_notes": "Great recipe! Minor adjustment suggested on cooking time.",
    "meal_kit_price": 19.99,
    "inventory_count": 50
  }'
```

Response: Updated RecipeResponse with new status and pricing.

**This makes the recipe available for customer purchase.**

#### 3. Reject Recipe
```bash
curl -X PUT http://localhost:8000/api/recipes/5/review \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "rejected",
    "chef_notes": "The ingredient list needs more detail. Please resubmit with quantities."
  }'
```

**Recipe remains draft and contributor can edit and resubmit.**

### Admin Workflow

#### 1. View Platform Analytics
```bash
curl -X GET http://localhost:8000/api/admin/analytics \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

Response:
```json
{
  "total_recipes": 25,
  "approved_recipes": 18,
  "pending_recipes": 3,
  "total_orders": 142,
  "total_revenue": 4250.75,
  "total_users": 89
}
```

#### 2. Seed Database (Test Data)
```bash
curl -X POST http://localhost:8000/api/admin/seed-database \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

Creates sample users, recipes, orders, and payments for testing.

## 6. Complete API Reference

### Base URL
```
http://localhost:8000/api
```

### Authentication Header (for protected endpoints)
```
Authorization: Bearer <access_token>
```

### Auth Endpoints

| Method | Endpoint | Auth | Role | Description |
|--------|----------|------|------|-------------|
| POST | /auth/register | No | Any | Create new account |
| POST | /auth/login | No | Any | Get JWT token |
| GET | /auth/me | Yes | Any | Get current user |

### Recipe Endpoints

| Method | Endpoint | Auth | Role | Description |
|--------|----------|------|------|-------------|
| POST | /recipes | Yes | Contributor | Create recipe |
| GET | /recipes | Yes | Any | List recipes (filtered by role) |
| GET | /recipes/pending | Yes | Chef | View submitted recipes |
| GET | /recipes/available | No | Any | View available meal kits |
| PUT | /recipes/{id}/submit | Yes | Contributor | Submit for review |
| PUT | /recipes/{id}/review | Yes | Chef | Approve/reject recipe |

### Order Endpoints

| Method | Endpoint | Auth | Role | Description |
|--------|----------|------|------|-------------|
| POST | /orders | Yes | Customer | Create order |
| GET | /orders/{id} | Yes | Customer/Admin | Get order details |
| GET | /orders | Yes | Customer/Admin | List orders |

### Payment Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | /payments/initiate | Yes | Start payment process |
| POST | /payments/webhook | No | PayPal callback (signature verified) |

### Admin Endpoints

| Method | Endpoint | Auth | Role | Description |
|--------|----------|------|------|-------------|
| GET | /admin/analytics | Yes | Admin | Platform statistics |
| GET | /admin/contributor/earnings | Yes | Contributor | View earnings |

### Image Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | /images/recipe/{name} | No | Fetch recipe image |

### Health Endpoint

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Check API status |

## 7. Examples and Tutorials

### Complete Customer Purchase Workflow

**Step 1: Register**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "customer@example.com",
    "username": "john_customer",
    "full_name": "John Smith",
    "password": "MyPassword123!",
    "role": "customer"
  }'
```

**Step 2: Login**
```bash
TOKEN=$(curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"john_customer","password":"MyPassword123!"}' \
  | jq -r '.access_token')
```

**Step 3: Browse Available Recipes**
```bash
curl -X GET http://localhost:8000/api/recipes/available
```

**Step 4: Create Order**
```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "123 Main St, City, State 12345",
    "items": [{"recipe_id": 1, "quantity": 1}]
  }'
```

**Step 5: Complete Payment**
- Open `payment_url` from response in browser
- Complete PayPal sandbox payment
- Order status updates to "confirmed"

### Complete Contributor to Sales Workflow

**Step 1: Register as Contributor**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "chef@example.com",
    "username": "recipe_creator",
    "full_name": "Jane Recipe",
    "password": "Password123!",
    "role": "contributor"
  }'
```

**Step 2: Login**
```bash
TOKEN=$(curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"recipe_creator","password":"Password123!"}' \
  | jq -r '.access_token')
```

**Step 3: Create Recipe**
```bash
curl -X POST http://localhost:8000/api/recipes \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Grilled Salmon with Lemon Butter",
    "description": "Fresh grilled salmon with herbs",
    "ingredients": "2x salmon fillets, butter, lemon, garlic, rosemary",
    "instructions": "1. Heat grill\n2. Season salmon\n3. Grill 10 min\n4. Plate with lemon",
    "prep_time_minutes": 10,
    "cook_time_minutes": 15,
    "servings": 2,
    "difficulty_level": "easy"
  }'
```

**Step 4: Submit for Review**
```bash
curl -X PUT http://localhost:8000/api/recipes/1/submit \
  -H "Authorization: Bearer $TOKEN"
```

**Step 5: Wait for Chef Review**
Check status periodically:
```bash
curl -X GET http://localhost:8000/api/recipes \
  -H "Authorization: Bearer $TOKEN"
```

**Step 6: Check Earnings After Approval**
```bash
curl -X GET http://localhost:8000/api/admin/contributor/earnings \
  -H "Authorization: Bearer $TOKEN"
```

## 8. Troubleshooting

### Common Issues and Solutions

**"Invalid credentials" on login**
- Verify username and password are correct
- Ensure account was successfully registered
- Check for typos

**"Insufficient inventory" when ordering**
- The requested quantity exceeds available stock
- Order smaller quantity or wait for stock to be replenished
- Check recipe details for inventory_count

**"Recipe not available" when ordering**
- Recipe has not been approved by a chef yet
- Recipe status is not "approved"
- Recipe is not marked as available (is_available = false)

**"Authorization failed" / 403 error**
- JWT token may have expired (valid for 24 hours)
- Log in again to get fresh token
- Verify you have required role for the endpoint

**PayPal payment URL not working**
- Ensure `PAYPAL_CLIENT_ID` and `PAYPAL_CLIENT_SECRET` are set
- Verify `PAYPAL_MODE=sandbox` for testing
- Check that mode matches your PayPal credentials

**Static files not loading**
- Ensure `version1/static/index.html` exists
- Check file permissions
- Restart server after adding static files

**Database locked error**
- Close all other database connections
- Ensure no other processes are using the database file
- For production, use PostgreSQL instead of SQLite

### Getting Help

1. **API Documentation**: Visit http://localhost:8000/docs for interactive Swagger UI
2. **GitHub Issues**: Open issue on https://github.com/YogeshwarSuresh/people-food-platform/issues
3. **Check Logs**: Look for error messages in server console output

### Testing the API

**Using Postman**
- Import `people-food-platform.postman_collection.json`
- Set `baseUrl` variable to `http://localhost:8000`
- After login, copy token to `authToken` variable

**Using curl**
- All examples in this manual are curl-compatible
- Store token in shell variable: `TOKEN=$(... | jq -r '.access_token')`
- Reference in subsequent requests: `-H "Authorization: Bearer $TOKEN"`

### Performance Tips

- Cache authentication tokens client-side
- Avoid repeated calls to `/recipes/available` - results change infrequently
- Use pagination (when implemented) for large result sets
- Close unused database sessions/connections

## Appendix: Data Schemas

### UserResponse
```json
{
  "user_id": 1,
  "email": "user@example.com",
  "username": "myusername",
  "full_name": "User Name",
  "role": "customer"
}
```

### RecipeResponse
```json
{
  "recipe_id": 1,
  "title": "Recipe Name",
  "description": "Recipe description",
  "ingredients": "ingredient1, ingredient2",
  "instructions": "step1, step2",
  "prep_time_minutes": 10,
  "cook_time_minutes": 20,
  "servings": 4,
  "difficulty_level": "medium",
  "status": "approved",
  "contributor_id": 2,
  "chef_notes": "Chef feedback",
  "meal_kit_price": 19.99,
  "is_available": true,
  "inventory_count": 50,
  "image_url": "https://example.com/image.jpg"
}
```

### OrderResponse
```json
{
  "order_id": 1,
  "order_number": "ORD-20251211-0001-1234",
  "total_amount": 59.99,
  "status": "pending",
  "created_at": "2025-12-11T10:30:00",
  "payment_status": "pending",
  "payment_method": "paypal"
}
```

### PaymentResponse
```json
{
  "payment_id": 1,
  "order_id": 1,
  "amount": 59.99,
  "status": "pending",
  "transaction_id": "PAYPAL-ABC123",
  "created_at": "2025-12-11T10:30:00"
}
```

---

**Last Updated**: December 2025
**Version**: 1.0.0
