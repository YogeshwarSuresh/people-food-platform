"""
Image proxy and recipe image fetching
Uses Spoonacular API (free tier) to fetch recipe images by name
"""
import requests
from fastapi import APIRouter, HTTPException, Path, Query
from functools import lru_cache

router = APIRouter(prefix="/api/images", tags=["images"])

# Spoonacular API key (free tier: 150 requests/day, no key required for basic search)
# For production, set SPOONACULAR_API_KEY env var
SPOONACULAR_API_KEY = ""  # Leave empty to use free tier (limited but works)

# Cache to avoid repeated API calls for same recipe
@lru_cache(maxsize=100)
def fetch_recipe_image_url(recipe_name: str) -> str:
    """Fetch recipe image URL from Spoonacular API"""
    try:
        # Use free tier endpoint (no API key required for basic search)
        # Returns recipes with image URLs
        url = "https://api.spoonacular.com/recipes/complexSearch"
        params = {
            "query": recipe_name,
            "number": 1,
            "addRecipeInformation": True,
            "fillIngredients": False,
        }
        
        # Add API key if available (higher rate limits)
        if SPOONACULAR_API_KEY:
            params["apiKey"] = SPOONACULAR_API_KEY
        
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        
        data = response.json()
        if data.get("results") and len(data["results"]) > 0:
            image_url = data["results"][0].get("image")
            if image_url:
                return image_url
    except Exception as e:
        print(f"Error fetching image for '{recipe_name}': {e}")
    
    # Fallback placeholder image
    return "https://via.placeholder.com/300x200?text=" + recipe_name.replace(" ", "+")


@router.get("/recipe/{recipe_name}")
async def get_recipe_image(recipe_name: str = Path(..., description="Recipe name to search for")):
    """Get image URL for a recipe by name"""
    try:
        image_url = fetch_recipe_image_url(recipe_name)
        return {
            "recipe_name": recipe_name,
            "image_url": image_url,
            "status": "success"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch image: {str(e)}")


@router.get("/proxy")
async def proxy_image(url: str = Query(..., description="Image URL to proxy")):
    """Proxy an image URL (CORS workaround)"""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        return {
            "url": url,
            "content_type": response.headers.get("content-type"),
            "data": response.content.decode("utf-8", errors="ignore") if "text" in response.headers.get("content-type", "") else None,
            "status": "success"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to proxy image: {str(e)}")
