"""
mood_food_data.py
------------------
Knowledge base that maps detected emotions to food recommendations.
This is Module 4 (Mood-Food Mapping Engine) from the project design.

Each mood maps to a list of dishes, each with:
- name
- cuisine
- description (why it fits the mood)
- tags (dietary / nutrition tags)
- spice_level (0-3)
- comfort_index (0-5) -> how "comforting" the dish is
- image_query -> simplified search term used to find a real photo
  (matches recipe/article titles better than the full display name)
"""

MOOD_FOOD_MAP = {
    "happy": [
        {"name": "Margherita Pizza", "cuisine": "Italian",
         "description": "A celebratory, shareable dish that matches high energy.",
         "tags": ["vegetarian"], "spice_level": 0, "comfort_index": 4,
         "image_query": "Margherita pizza"},
        {"name": "Chicken Biryani", "cuisine": "Indian",
         "description": "Festive, flavorful, perfect for celebrating good moods.",
         "tags": ["non-vegetarian"], "spice_level": 2, "comfort_index": 5,
         "image_query": "Chicken biryani"},
        {"name": "Chocolate Brownie Sundae", "cuisine": "Dessert",
         "description": "A rewarding treat to match positive energy.",
         "tags": ["vegetarian", "dessert"], "spice_level": 0, "comfort_index": 5,
         "image_query": "Chocolate brownie"},
    ],
    "sad": [
        {"name": "Mac and Cheese", "cuisine": "American",
         "description": "Warm, creamy comfort food known to soothe low moods.",
         "tags": ["vegetarian", "comfort"], "spice_level": 0, "comfort_index": 5,
         "image_query": "Macaroni and cheese"},
        {"name": "Tomato Soup with Grilled Cheese", "cuisine": "American",
         "description": "Warmth and simplicity help ease sadness.",
         "tags": ["vegetarian", "comfort"], "spice_level": 0, "comfort_index": 5,
         "image_query": "Tomato soup"},
        {"name": "Hot Chocolate", "cuisine": "Beverage",
         "description": "Contains mild mood-lifting compounds; classic comfort drink.",
         "tags": ["vegetarian", "beverage"], "spice_level": 0, "comfort_index": 4,
         "image_query": "Hot chocolate"},
    ],
    "stressed": [
        {"name": "Oatmeal with Banana", "cuisine": "Breakfast",
         "description": "Complex carbs + magnesium help calm the nervous system.",
         "tags": ["vegetarian", "healthy"], "spice_level": 0, "comfort_index": 3,
         "image_query": "Oatmeal porridge"},
        {"name": "Dark Chocolate (70%+)", "cuisine": "Snack",
         "description": "Known to lower cortisol and ease stress in moderation.",
         "tags": ["vegetarian", "snack"], "spice_level": 0, "comfort_index": 4,
         "image_query": "Dark chocolate"},
        {"name": "Chamomile Tea", "cuisine": "Beverage",
         "description": "Herbal, calming, caffeine-free choice for anxious moments.",
         "tags": ["vegan", "beverage"], "spice_level": 0, "comfort_index": 3,
         "image_query": "Chamomile tea"},
    ],
    "angry": [
        {"name": "Spicy Buffalo Wings", "cuisine": "American",
         "description": "Crunch and heat provide a physical outlet for frustration.",
         "tags": ["non-vegetarian", "spicy"], "spice_level": 3, "comfort_index": 4,
         "image_query": "Buffalo wings"},
        {"name": "Spicy Peanut Noodles", "cuisine": "Asian",
         "description": "Bold flavor helps redirect intense emotion.",
         "tags": ["vegetarian", "spicy"], "spice_level": 3, "comfort_index": 3,
         "image_query": "Peanut noodles"},
        {"name": "Crunchy Nachos", "cuisine": "Mexican",
         "description": "The crunching motion can help release tension.",
         "tags": ["vegetarian", "snack"], "spice_level": 2, "comfort_index": 3,
         "image_query": "Nachos"},
    ],
    "bored": [
        {"name": "Fusion Sushi Burrito", "cuisine": "Fusion",
         "description": "Novel combination to break monotony.",
         "tags": ["non-vegetarian", "adventurous"], "spice_level": 1, "comfort_index": 3,
         "image_query": "Sushi burrito"},
        {"name": "Street-Style Loaded Fries", "cuisine": "Fusion",
         "description": "Fun, shareable, and different from everyday meals.",
         "tags": ["vegetarian", "snack"], "spice_level": 1, "comfort_index": 3,
         "image_query": "Loaded fries"},
        {"name": "DIY Taco Bar", "cuisine": "Mexican",
         "description": "Interactive eating experience to fight boredom.",
         "tags": ["customizable"], "spice_level": 1, "comfort_index": 3,
         "image_query": "Tacos"},
    ],
    "energetic": [
        {"name": "Grilled Chicken Salad", "cuisine": "Healthy",
         "description": "Light, protein-rich fuel to match high energy.",
         "tags": ["non-vegetarian", "healthy"], "spice_level": 0, "comfort_index": 2,
         "image_query": "Grilled chicken salad"},
        {"name": "Smoothie Bowl", "cuisine": "Healthy",
         "description": "Fresh, energizing, nutrient-dense choice.",
         "tags": ["vegetarian", "healthy"], "spice_level": 0, "comfort_index": 2,
         "image_query": "Smoothie bowl"},
        {"name": "Grilled Fish Tacos", "cuisine": "Mexican",
         "description": "Light yet satisfying, keeps energy up without heaviness.",
         "tags": ["non-vegetarian", "healthy"], "spice_level": 1, "comfort_index": 3,
         "image_query": "Fish taco"},
    ],
    "romantic": [
        {"name": "Creamy Alfredo Pasta", "cuisine": "Italian",
         "description": "Classic shareable dish for intimate settings.",
         "tags": ["vegetarian"], "spice_level": 0, "comfort_index": 4,
         "image_query": "Fettuccine Alfredo"},
        {"name": "Chocolate Fondue", "cuisine": "Dessert",
         "description": "Interactive, indulgent dessert for two.",
         "tags": ["vegetarian", "dessert"], "spice_level": 0, "comfort_index": 5,
         "image_query": "Chocolate fondue"},
        {"name": "Wine-Paired Cheese Platter", "cuisine": "European",
         "description": "Elegant, slow-paced sharing food.",
         "tags": ["vegetarian"], "spice_level": 0, "comfort_index": 4,
         "image_query": "Cheese platter"},
    ],
    "lonely": [
        {"name": "Ramen Noodle Bowl", "cuisine": "Japanese",
         "description": "Warm, filling, single-serve comfort food.",
         "tags": ["comfort"], "spice_level": 1, "comfort_index": 5,
         "image_query": "Ramen"},
        {"name": "Grilled Cheese Sandwich", "cuisine": "American",
         "description": "Simple nostalgic comfort food, easy to make solo.",
         "tags": ["vegetarian", "comfort"], "spice_level": 0, "comfort_index": 4,
         "image_query": "Grilled cheese sandwich"},
        {"name": "Khichdi (Comfort Rice & Lentils)", "cuisine": "Indian",
         "description": "Simple, warm, nostalgic home-style comfort food.",
         "tags": ["vegetarian", "comfort"], "spice_level": 0, "comfort_index": 5,
         "image_query": "Khichdi"},
    ],
}

# Healthier alternative suggestions (Module 10 - Wellness Layer)
HEALTHY_ALTERNATIVES = {
    "Mac and Cheese": "Whole-wheat pasta with light cheese sauce and steamed broccoli",
    "Chocolate Brownie Sundae": "Greek yogurt with dark chocolate shavings and berries",
    "Spicy Buffalo Wings": "Baked spicy cauliflower bites",
    "Chicken Biryani": "Brown rice vegetable pulao with grilled chicken",
    "Crunchy Nachos": "Baked veggie chips with salsa and hummus",
}


def get_recommendations(mood: str, top_n: int = 3):
    """Return top_n food recommendations for a given mood."""
    mood = mood.lower().strip()
    return MOOD_FOOD_MAP.get(mood, MOOD_FOOD_MAP["happy"])[:top_n]


def get_healthy_alternative(dish_name: str):
    return HEALTHY_ALTERNATIVES.get(dish_name)


def all_moods():
    return list(MOOD_FOOD_MAP.keys())