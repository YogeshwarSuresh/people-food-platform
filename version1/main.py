"""
People's Food Platform - FastAPI Application
Main entry point for the API server
"""
import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse

from config import API_TITLE, API_VERSION, STATIC_DIR, INDEX_FILE
from database import Base, engine
from routers import auth, recipes, orders, admin, payments, images

# Create tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(title=API_TITLE, version=API_VERSION)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
try:
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
except Exception as e:
    print(f"Warning: Could not mount static files: {e}")

# Include routers
app.include_router(auth.router)
app.include_router(recipes.router)
app.include_router(orders.router)
app.include_router(admin.router)
app.include_router(payments.router)
app.include_router(images.router)


# Root endpoints
@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Serve frontend index.html"""
    if not INDEX_FILE.exists():
        return {"message": "Frontend not found"}
    return FileResponse(INDEX_FILE)


@app.get("/home", response_class=HTMLResponse, include_in_schema=False)
async def serve_home():
    """Serve home page"""
    index_path = os.path.join("static", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return "<h1>Welcome to People's Food Platform</h1>"


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "API is running"}


@app.post("/api/admin/seed-database")
async def seed_database():
    """Seed database with sample data"""
    from seed import seed_database as run_seed
    try:
        result = run_seed()
        return {"status": "success", "message": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
