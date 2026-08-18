"""
Central configuration for the Intelligent Viral Content Idea Finder Agent.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# --- Gemini API Configuration ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# --- Server Settings ---
SERVER_PORT = int(os.getenv("PORT", 5001))
SERVER_HOST = os.getenv("HOST", "127.0.0.1")
DEBUG = os.getenv("DEBUG", "False").lower() in ("true", "1", "t")

# --- Agent Settings ---
DEFAULT_IDEAS_COUNT = 6
MAX_POSTS_PER_SOURCE = 15
TOTAL_TOP_POSTS_FOR_ANALYSIS = 30
REQUEST_TIMEOUT = 12

# --- Scraper User Agents ---
USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36 TrendPulse/2.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
]

# --- Creator Niche Presets for Quick Selection ---
NICHE_PRESETS = [
    {"label": "✨ Skincare", "value": "Skincare"},
    {"label": "👗 Fashion & Style", "value": "Fashion"},
    {"label": "💪 Workout & Gym", "value": "Workout"},
    {"label": "🥗 Fat Loss & Diet", "value": "Fatloss"},
    {"label": "💼 Business & Startups", "value": "Business"},
    {"label": "💻 Tech & Gadgets", "value": "Tech"},
    {"label": "✈️ Travel & Nomads", "value": "Travel"},
    {"label": "🍳 Cooking & Recipes", "value": "Cooking"},
    {"label": "💰 Personal Finance", "value": "Personal Finance"},
    {"label": "🎮 Gaming", "value": "Gaming"},
    {"label": "💄 Beauty & Makeup", "value": "Beauty"},
    {"label": "🧠 Self Improvement", "value": "Self Improvement"}
]
