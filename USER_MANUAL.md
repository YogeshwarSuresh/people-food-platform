**People's Food Platform — User Manual**

This manual explains how to install, configure, run, and use the People's Food Platform API and frontend shipped in this repository. It covers quick-start steps, configuration, API endpoints, common tasks (seeding, uploads, payments), and basic troubleshooting.

**Overview**
- **Project**: People's Food Platform — a FastAPI-based backend with a static frontend.
- **Repo layout**: key files are in `version1/` (API code), static frontend in `version1/static` served at `/static`, and the main entrypoint is `version1/main.py`.
- **Supported features**: authentication, recipes API, orders, admin utilities, payments (PayPal integration), image handling, and a simple frontend.

**Prerequisites**
- **Python**: Python 3.9+ recommended.
- **System tools**: `git`, `virtualenv` or `python -m venv`.
- **Ports**: default server port is `8000`.

**Installation (local)**
- **Clone repository**:

```bash
git clone <repo-url>
cd "people-food-platform"
```

- **Create and activate virtual environment**:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

- **Install dependencies**:

```bash
pip install -r requirements.txt
```

**Configuration**
- **Application settings**: The main configuration file is `version1/config.py`.
- **Database**: Default uses SQLite at `sqlite:///./peoples_food.db`. This file will be created in the project root when the app first runs.
- **Security**: Change `SECRET_KEY` in `version1/config.py` for production, or set it via environment variables when deploying.
- **PayPal integration**: Set these environment variables:

```
PAYPAL_CLIENT_ID
PAYPAL_CLIENT_SECRET
PAYPAL_MODE (sandbox|live)
PAYPAL_WEBHOOK_ID
```

Export them in your shell or configure them in your hosting platform (e.g., Heroku). Example:

```bash
export PAYPAL_CLIENT_ID=your_client_id
export PAYPAL_CLIENT_SECRET=your_secret
export PAYPAL_MODE=sandbox
export PAYPAL_WEBHOOK_ID=your_webhook_id
```

**Running the Application (development)**
- **Run with Python (simple)**:

```bash
python version1/main.py
```

- **Run with Uvicorn (recommended for dev with autoreload)**:

```bash
uvicorn version1.main:app --reload --host 0.0.0.0 --port 8000
```

- **Notes**: The FastAPI app mounts static files at `/static` and serves `version1/static/index.html` at the root (`/`) if present.

**Seeding the Database**
- The app exposes a convenience endpoint to seed sample data:

- **HTTP (recommended after server is running)**:

```bash
curl -X POST http://localhost:8000/api/admin/seed-database
```

- **Local/one-off**: You can also run the seed module (depending on import path) from the repo root; for example:

```bash
python -c "from version1.seed import seed_database; print(seed_database())"
```

**Key API Endpoints (quick reference)**
- **Health**: `GET /api/health` — returns API health status.
- **Static and Frontend**: `GET /` or `GET /home` — serves the frontend `index.html` if available. Static assets at `/static/*`.
- **Auth router (`version1/routers/auth.py`)**: typical endpoints include
  - `POST /api/auth/register` — create a new user.
  - `POST /api/auth/login` — obtain authentication token.
  - `GET /api/auth/me` — get current user info (requires auth).
- **Recipes router (`version1/routers/recipes.py`)**:
  - `GET /api/recipes` — list recipes
  - `GET /api/recipes/{id}` — get recipe details
  - `POST /api/recipes` — create (requires auth/permissions)
  - `PUT /api/recipes/{id}` — update
  - `DELETE /api/recipes/{id}` — delete
- **Orders router (`version1/routers/orders.py`)**:
  - `POST /api/orders` — create an order
  - `GET /api/orders/{id}` — order status/details
  - `GET /api/orders` — list user orders
- **Payments router (`version1/routers/payments.py`)**:
  - `POST /api/payments/create` — create payment (PayPal)
  - `POST /api/payments/webhook` — webhook endpoint for PayPal events
- **Images router (`version1/routers/images.py`)**:
  - `POST /api/images/upload` — upload images
  - `GET /api/images/{filename}` — retrieve image
- **Admin router (`version1/routers/admin.py`)**:
  - Admin-only endpoints such as `POST /api/admin/seed-database`.

Note: Exact endpoint names may vary slightly; consult `version1/routers/*.py` for full details and parameter schemas.

**Authentication and Security**
- The app uses JWT-based tokens (see `version1/security.py`). After login you will receive an access token which must be sent in the `Authorization` header as `Bearer <token>` for protected endpoints.

**Database & Migrations**
- The project uses SQLAlchemy with `Base.metadata.create_all(bind=engine)` in `version1/main.py` to create tables automatically for development.
- For production use, consider switching to Alembic for migrations and a persistent DB (Postgres, MySQL).

**Frontend**
- The static frontend is served from `version1/static`. The app attempts to mount the directory defined by `STATIC_DIR` in `version1/config.py` and serves `index.html` at `/`.

**Payments (PayPal)**
- The application reads PayPal credentials from environment variables. Without these credentials, PayPal-related endpoints will not function properly.
- Use `PAYPAL_MODE=sandbox` for testing with sandbox credentials.

**Image Uploads**
- Image uploads are handled by the `images` router and stored either in the `static` directory or a configured storage location. Ensure `version1/static` is writable by the running process.

**Troubleshooting**
- **Static not mounting**: If you see a warning similar to "Could not mount static files", ensure `version1/static/index.html` exists and `STATIC_DIR` path is correct in `version1/config.py`.
- **Database locked**: If SQLite raises a lock error, ensure no other process is writing to the DB or switch to another DB engine for concurrent writes.
- **Missing PayPal env vars**: Payment endpoints will fail — export `PAYPAL_CLIENT_ID` and `PAYPAL_CLIENT_SECRET`.
- **Secret key in production**: Replace `SECRET_KEY` in `version1/config.py` or set it via environment variable.

**Deployment Notes**
- The repo contains a `Procfile` and `runtime.txt`, indicating a Heroku-friendly layout. On Heroku set the environment variables and add a production DB (Heroku Postgres).
- Example Heroku `Procfile` entry might be:

```
web: uvicorn version1.main:app --host=0.0.0.0 --port=${PORT:-8000}
```

**Developer Notes & Extensibility**
- **Routers**: Add new functionality by creating new routers under `version1/routers` and including them in `version1/main.py`.
- **Schemas**: Request/response schemas are in `version1/schemas.py`.
- **Models**: DB models live in `version1/models.py`.

**Common Commands**
- Install deps:

```bash
pip install -r requirements.txt
```

- Run server (dev):

```bash
uvicorn version1.main:app --reload --host 0.0.0.0 --port 8000
```

- Seed DB:

```bash
curl -X POST http://localhost:8000/api/admin/seed-database
```

**FAQ**
- Q: How do I change the default DB? A: Update `SQLALCHEMY_DATABASE_URL` in `version1/config.py` or provide a DATABASE_URL environment variable and update the DB code to read it.
- Q: Where are user passwords handled? A: See `version1/security.py` for password hashing and token creation.

**Contact & Support**
- For code-level issues, open an issue in the repository. For configuration or deployment help, provide the full error text and environment details (OS, Python version, and the commands you ran).

**Appendix**
- **Files of interest**:
  - `version1/main.py` — app entrypoint
  - `version1/config.py` — configuration
  - `version1/database.py` — DB engine and session
  - `version1/seed.py` — seeding script
  - `version1/routers/` — API route modules
  - `version1/static/` — frontend assets

---
If you'd like, I can also:
- generate a condensed Quick Start README,
- add example Postman/Insomnia collection for the API,
- or create environment-specific `.env.example` files for local development.

End of manual.
