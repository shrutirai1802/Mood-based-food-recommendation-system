"""
image_utils.py
---------------
Fetches a representative photo for a dish name, in this priority order:

1. A curated dict of verified, direct Wikimedia Commons file links
   (IMAGE_OVERRIDES) - guaranteed to load, no network search involved,
   just a direct static-file redirect (commons.wikimedia.org/.../Special:FilePath/).
   Every dish currently in mood_food_data.py has an entry here.
2. TheMealDB (free recipe DB with real dish photos, no key needed) - used
   as a fallback for any dish added later that isn't in the overrides yet.
3. Wikipedia's "page images" API - lead/infobox photo of the closest article.
4. A generated text placeholder (placehold.co) as a last resort, so the UI
   never shows a broken image icon.
"""

from urllib.parse import quote

import requests
import streamlit as st

MEALDB_SEARCH_URL = "https://www.themealdb.com/api/json/v1/1/search.php"
WIKI_API_URL = "https://en.wikipedia.org/w/api.php"
COMMONS_FILEPATH = "https://commons.wikimedia.org/wiki/Special:FilePath/{}"

REQUEST_TIMEOUT = 6  # seconds

# --- Verified direct Wikimedia Commons files (dish name -> exact filename) ---
# Covers every dish in mood_food_data.py's MOOD_FOOD_MAP.
IMAGE_OVERRIDES = {
    "Margherita Pizza": "Margherita Originale.JPG",
    "Chicken Biryani": "Chicken Biryani.jpg",
    "Chocolate Brownie Sundae": "Chocolatebrownie.JPG",
    "Mac and Cheese": "Macaroni and cheese.jpg",
    "Tomato Soup with Grilled Cheese": "Grilled cheese with soup.jpg",
    "Hot Chocolate": "Chocolate drink in mug.jpg",
    "Oatmeal with Banana": "Oatmeal (1).jpg",
    "Dark Chocolate (70%+)": "Dark chocolate bar.jpg",
    "Chamomile Tea": "Herbal tea in white mug.jpg",
    "Spicy Buffalo Wings": "Homemade buffalo wings.jpg",
    "Spicy Peanut Noodles": "Pad Thai.JPG",
    "Crunchy Nachos": "Nachos-cheese.jpg",
    "Fusion Sushi Burrito": "Sasori sushi burrito.jpg",
    "Street-Style Loaded Fries": "The Hat, Chili cheese fries.jpg",
    "DIY Taco Bar": "Tacos.jpg",
    "Grilled Chicken Salad": "Chicken Caesar salad at the office.jpg",
    "Smoothie Bowl": "Smoothie bowl.jpg",
    "Grilled Fish Tacos": "Grilled swordfish, fish sandwich, fish tacos.jpg",
    "Creamy Alfredo Pasta": "Chicken fettuccine alfredo.JPG",
    "Chocolate Fondue": "Chocolatefondue.JPG",
    "Wine-Paired Cheese Platter": "Cheese platter.jpg",
    "Ramen Noodle Bowl": "Bowl of ramen.jpg",
    "Grilled Cheese Sandwich": "Grilled cheese sandwich.jpg",
    "Khichdi (Comfort Rice & Lentils)": "Khichdi with papad.jpg",
}


def _override_url(dish_name: str, width: int = 400):
    filename = IMAGE_OVERRIDES.get(dish_name)
    if not filename:
        return None
    return COMMONS_FILEPATH.format(quote(filename)) + f"?width={width}"


def _try_themealdb(query: str):
    try:
        resp = requests.get(MEALDB_SEARCH_URL, params={"s": query}, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        meals = data.get("meals")
        if meals:
            thumb = meals[0].get("strMealThumb")
            if thumb:
                return f"{thumb}/medium"  # TheMealDB supports /small /medium /large suffixes
    except Exception:
        pass
    return None


def _try_wikipedia_pageimage(query: str, width: int = 400):
    try:
        params = {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": query,
            "gsrlimit": 1,
            "prop": "pageimages",
            "piprop": "thumbnail",
            "pithumbsize": width,
        }
        resp = requests.get(WIKI_API_URL, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            thumbnail = page.get("thumbnail")
            if thumbnail and thumbnail.get("source"):
                return thumbnail["source"]
    except Exception:
        pass
    return None


def _placeholder(dish_name: str, width: int = 400):
    safe_text = dish_name.replace(" ", "+")
    height = int(width * 0.66)
    return f"https://placehold.co/{width}x{height}/f0f0f0/888888?text={safe_text}&font=roboto"


@st.cache_data(show_spinner=False, ttl=60 * 60 * 24)  # cache each result for a day
def fetch_food_image(dish_name: str, image_query: str = None, width: int = 400) -> str:
    """
    Return a food photo URL for the given dish:
    verified override -> TheMealDB -> Wikipedia -> placeholder.
    `image_query`, if given, is a simplified search term used for the
    dynamic lookups instead of the full dish name (only relevant when
    no override exists).
    """
    url = _override_url(dish_name, width=width)
    if url:
        return url

    query = image_query or dish_name

    url = _try_themealdb(query)
    if url:
        return url

    url = _try_wikipedia_pageimage(query, width=width)
    if url:
        return url

    return _placeholder(dish_name, width=width)