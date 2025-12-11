# People's Food Platform — Quick Start

This quick start helps you run the People's Food Platform locally.

## Requirements
- Python 3.9+
- `git`
- `virtualenv` (or use `python -m venv`)

## Clone & install
```bash
git clone <repo-url>
cd "people-food-platform"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Environment
Copy `.env.example` to `.env` (or export variables in your shell). Important variables:

- `SECRET_KEY` — change for production
- `SQLALCHEMY_DATABASE_URL` — default SQLite provided
- `PAYPAL_CLIENT_ID`, `PAYPAL_CLIENT_SECRET`, `PAYPAL_MODE`, `PAYPAL_WEBHOOK_ID` — PayPal integration

## Run (development)
```bash
uvicorn version1.main:app --reload --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000` to view the frontend (if `version1/static/index.html` exists). API docs are available at `http://localhost:8000/docs`.

## Seed database
After starting the server, seed sample data:
```bash
curl -X POST http://localhost:8000/api/admin/seed-database
```

## Postman collection
Use `people-food-platform.postman_collection.json` in the repo for common requests. Replace `{{baseUrl}}` with `http://localhost:8000` and `{{authToken}}` with a Bearer token after login.

## Troubleshooting
- If static files are not served, ensure `version1/static/index.html` exists.
- For PayPal issues, verify your sandbox/production credentials and `PAYPAL_MODE`.

## Next steps
- Consider adding Alembic for DB migrations and switching to Postgres for production.
