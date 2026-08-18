"""
Niche Discovery Engine:
Intelligently analyzes any creator niche (e.g., Skincare, Fashion, Workout, Fatloss, Business, Tech, Travel, Cooking, Finance, Gaming)
and dynamically determines:
1. Target Subreddits to scrape
2. Target Twitter / X queries, hashtags, and creator handles
3. Target Blog & Publication queries (Google News RSS, Medium, Dev.to, HN)
4. Key audience pain points & viral angle archetypes
"""
import json
import re
from typing import Dict, List, Any
from google import genai
import config

# Comprehensive creator niche knowledge base for instant high-signal mapping
CREATOR_NICHE_MAP = {
    "skincare": {
        "subreddits": ["SkincareAddiction", "AsianBeauty", "30PlusSkinCare", "DermatologyQuestions", "SkincareAddicts", "acne", "Beauty", "Rosacea"],
        "x_queries": ["skincare routine viral", "skincare holy grail", "dermatologist skincare tip", "acne barrier repair", "sunscreen review"],
        "x_handles": ["DrDrayzday", "LabMuffin", "hyram", "skinbydrazi", "charlotteparm"],
        "blog_tags": ["skincare", "beauty", "dermatology", "health", "anti-aging"],
        "news_queries": ["skincare ingredients dermatologist", "skincare routine viral trend", "sunscreen research barrier"],
        "viral_angles": [
            "The #1 skincare ingredient ruining your skin barrier (and what to use instead)",
            "Dermatologist reacts: 3 viral skincare hacks that are actually dangerous",
            "My 4-step glass skin routine that transformed my acne in 60 days",
            "Stop wasting money on $80 serums: The $12 drugstore holy grail that dermatologists swear by"
        ]
    },
    "fashion": {
        "subreddits": ["malefashionadvice", "femalefashionadvice", "streetwear", "frugalmalefashion", "OUTFITS", "fashion", "Sneakers", "capsulewardrobe"],
        "x_queries": ["fashion trends 2026", "outfit formula aesthetic", "capsule wardrobe essentials", "streetwear fit inspo"],
        "x_handles": ["dieworkwear", "wisdm8", "highsnobiety", "GQMagazine", "voguemagazine"],
        "blog_tags": ["fashion", "style", "streetwear", "trends", "clothing"],
        "news_queries": ["fashion trends styling", "capsule wardrobe viral", "streetwear trend breakdown"],
        "viral_angles": [
            "3 styling rules that instantly make any cheap outfit look designer",
            "The 2026 fashion trend everyone is wearing wrong (and how to fix it)",
            "The 10-piece capsule wardrobe that creates 50+ luxury looks",
            "Stop buying trendy clothes: 5 timeless essentials every closet needs"
        ]
    },
    "workout": {
        "subreddits": ["fitness", "bodyweightfitness", "GYM", "weightroom", "Hypertrophy", "naturalbodybuilding", "crossfit", "strength_training"],
        "x_queries": ["muscle hypertrophy science", "workout split routine", "progressive overload tip", "glute hypertrophy workout"],
        "x_handles": ["BradSchoenfeld", "JeffNippard", "athleanx", "hubermanlab", "PeterAttiaMD"],
        "blog_tags": ["fitness", "workout", "bodybuilding", "exercise", "strength"],
        "news_queries": ["muscle hypertrophy scientific study", "workout routine progressive overload", "strength training science"],
        "viral_angles": [
            "Why your chest/glutes aren't growing: The exercise mistake 90% of gym-goers make",
            "Science-backed workout split: How to build maximum muscle in just 3 days a week",
            "Stop doing 20 sets per workout: The high-intensity method that doubled my gains",
            "3 workout myths fitness influencers won't stop lying to you about"
        ]
    },
    "fatloss": {
        "subreddits": ["loseit", "weightloss", "CICO", "1200isplenty", "intermittentfasting", "nutrition", "ketoscience", "volumeeating"],
        "x_queries": ["fat loss calorie deficit", "high protein fat loss meal", "metabolism fat loss science", "stop binge eating tip"],
        "x_handles": ["DrTedNaiman", "foundmyfitness", "PeterAttiaMD", "biolayne", "SyattFitness"],
        "blog_tags": ["weight-loss", "nutrition", "diet", "fitness", "health"],
        "news_queries": ["sustainable fat loss study", "calorie deficit high protein", "visceral fat loss science"],
        "viral_angles": [
            "The brutal truth about why you're not losing weight in a 'calorie deficit'",
            "How I lost 30lbs without giving up carbs, pizza, or social dinners",
            "3 high-volume meals that keep you full all day with under 400 calories",
            "The hidden mistake slowing down your metabolism after age 25"
        ]
    },
    "business": {
        "subreddits": ["entrepreneur", "smallbusiness", "business", "startups", "SaaS", "ecommerce", "SideProject", "marketing"],
        "x_queries": ["business breakdown case study", "profitable micro business", "how to scale revenue", "business strategy framework"],
        "x_handles": ["AlexHormozi", "levelsio", "shl", "ShaanVP", "theSamParr", "codie_sanchez"],
        "blog_tags": ["business", "entrepreneurship", "startup", "marketing", "leadership"],
        "news_queries": ["profitable small business strategy", "startup revenue growth case study", "entrepreneurship trends"],
        "viral_angles": [
            "How this boring 1-person business makes $40,000/month with zero employees",
            "3 costly business mistakes that cause 90% of new startups to fail in year 1",
            "The exact pricing strategy that doubled our revenue without getting new customers",
            "If I had $0 and needed to build a $10k/month business in 2026, here is the blueprint"
        ]
    },
    "tech": {
        "subreddits": ["technology", "gadgets", "tech", "hardware", "software", "apple", "Android", "ArtificialIntelligence"],
        "x_queries": ["tech gadget review viral", "future tech breakthrough", "Apple vs Android feature", "new tech productivity tool"],
        "x_handles": ["MKBHD", "tim_cook", "sundarpichai", "sama", "Dave2D", "LinusTech"],
        "blog_tags": ["tech", "technology", "gadgets", "software", "ai"],
        "news_queries": ["technology breakthrough new release", "consumer tech innovation", "smart gadgets review"],
        "viral_angles": [
            "5 secret tech settings on your phone you need to turn off right now",
            "The new gadget in 2026 that makes your laptop look completely obsolete",
            "Why tech companies don't want you to know about this free software alternative",
            "The biggest tech scam of the year and why millions of people are falling for it"
        ]
    },
    "travel": {
        "subreddits": ["travel", "solotravel", "Shoestring", "digitalnomad", "backpacking", "awardtravel", "japantravel", "EuropeTravel"],
        "x_queries": ["travel hack flight points", "hidden gem destination", "solo travel guide", "budget travel itinerary"],
        "x_handles": ["ThePointsGuy", "nomadicmatt", "LexieLimitless", "JohnnyJet"],
        "blog_tags": ["travel", "tourism", "digital-nomad", "adventure", "vacation"],
        "news_queries": ["travel hacks flight savings", "hidden gem travel destination 2026", "solo travel safety tips"],
        "viral_angles": [
            "The secret Google Flights trick that gets you $1,200 international flights for $300",
            "5 overrated travel destinations you should skip (and where to go instead)",
            "How I travel full-time for less than the cost of renting an apartment",
            "The ultimate 7-day itinerary for the most underrated country in the world"
        ]
    },
    "cooking": {
        "subreddits": ["Cooking", "recipes", "EatCheapAndHealthy", "MealPrepSunday", "food", "Baking", "seriouseats", "castiron"],
        "x_queries": ["viral cooking recipe 15 minutes", "restaurant cooking secret", "easy high protein meal prep", "air fryer recipe hack"],
        "x_handles": ["GordonRamsay", "kenjilopezalt", "nytfood", "food52", "bingingwithbabish"],
        "blog_tags": ["cooking", "recipes", "food", "meal-prep", "baking"],
        "news_queries": ["viral recipe restaurant secret", "quick healthy weeknight dinner", "culinary science techniques"],
        "viral_angles": [
            "The restaurant cooking secret that makes cheap chicken taste like a $50 steakhouse meal",
            "3 cooking mistakes that are ruining your dinner (and the 10-second fix)",
            "My 15-minute high-protein dinner that costs under $4 per serving",
            "The single kitchen tool under $20 that replaced 5 bulky appliances in my kitchen"
        ]
    },
    "beauty": {
        "subreddits": ["MakeupAddiction", "Beauty", "muacjdiscussion", "drugstoreMUA", "HaircareScience", "Nails", "curlyhair"],
        "x_queries": ["makeup tutorial viral hack", "beauty product dupe", "haircare transformation routine", "lip combo trend"],
        "x_handles": ["NikkieTutorials", "JamesCharles", "hudabeauty", "glamlifeguru"],
        "blog_tags": ["beauty", "makeup", "cosmetics", "haircare", "lifestyle"],
        "news_queries": ["viral makeup dupes drugstore", "haircare science routine", "beauty trend aesthetics"],
        "viral_angles": [
            "Stop buying the $48 viral foundation: This $9 drugstore dupe is 10x better",
            "The 3-step contouring technique that instantly lifts your face",
            "Why your hair is always frizzy and dry (the shower mistake you don't know you're making)",
            "5 luxury beauty products that are a complete waste of money vs 3 that are 100% worth it"
        ]
    },
    "finance": {
        "subreddits": ["personalfinance", "FinancialIndependence", "investing", "stocks", "wallstreetbets", "Bogleheads", "passive_income", "CreditCards"],
        "x_queries": ["money habit financial freedom", "index funds compounding formula", "credit card points hack", "side hustle passive income"],
        "x_handles": ["RamitSethi", "GrahamStephan", "HumphreyYang", "AliAbdaal", "DaveRamsey"],
        "blog_tags": ["finance", "investing", "money", "personal-finance", "wealth"],
        "news_queries": ["personal finance investing strategy", "passive income stream ideas", "high yield savings index investing"],
        "viral_angles": [
            "The money trap keeping middle-class workers broke (and how the wealthy avoid it)",
            "How investing just $100/month in your 20s turns into $1.2M with zero stress",
            "3 credit card rules that will get you free first-class flights every single year",
            "The brutal math behind why buying a new car is destroying your wealth"
        ]
    },
    "gaming": {
        "subreddits": ["gaming", "pcgaming", "Games", "NintendoSwitch", "PlayStation", "Twitch", "SteamDeck", "pcmasterrace"],
        "x_queries": ["gaming news viral clip", "best PC build settings", "hidden gaming easter egg", "game review breakdown"],
        "x_handles": ["IGN", "geoffkeighley", "Ninja", "shroud", "JakeSucky"],
        "blog_tags": ["gaming", "video-games", "esports", "pc-gaming", "twitch"],
        "news_queries": ["video game update release", "gaming pc optimization settings", "gameplay mechanics breakdown"],
        "viral_angles": [
            "The hidden graphics setting in games that gives you a free 30+ FPS boost",
            "Why this highly anticipated $70 game is a massive disappointment",
            "5 secret game mechanics in popular games that took players years to discover",
            "The $500 budget PC build that runs every modern game at 120 FPS"
        ]
    },
    "self improvement": {
        "subreddits": ["productivity", "getdisciplined", "selfimprovement", "decidingtobetter", "booksuggestions", "meditation", "LifeProTips"],
        "x_queries": ["habit building atomic habits", "discipline dopamine detox", "daily routine high performer", "mental clarity protocol"],
        "x_handles": ["JamesClear", "AliAbdaal", "SahilBloom", "hubermanlab", "fortelabs"],
        "blog_tags": ["productivity", "self-improvement", "habits", "psychology", "discipline"],
        "news_queries": ["neuroscience habit formation", "productivity techniques deep work", "dopamine detox focus"],
        "viral_angles": [
            "Why motivation is a scam: The 2-minute rule that builds unbreakable discipline",
            "The 5-hour Sunday routine that organizes your entire life and eliminates burnout",
            "How doing a 7-day dopamine detox fixed my focus and attention span",
            "3 uncomfortable truths about self-discipline that will save you 5 years of regret"
        ]
    }
}


def _match_fallback_niche(niche: str) -> Dict[str, Any]:
    """
    Intelligent heuristic fallback that builds targeted subreddits,
    X search queries, and blog feeds from any creator niche.
    """
    niche_lower = niche.lower().strip()
    clean_words = [w for w in re.findall(r"\w+", niche_lower) if len(w) > 2]
    
    # Direct alias resolution
    alias_map = {
        "fat loss": "fatloss",
        "weight loss": "fatloss",
        "diet": "fatloss",
        "gym": "workout",
        "fitness": "workout",
        "bodybuilding": "workout",
        "style": "fashion",
        "clothes": "fashion",
        "outfits": "fashion",
        "skin": "skincare",
        "makeup": "beauty",
        "hair": "beauty",
        "money": "finance",
        "investing": "finance",
        "software": "tech",
        "ai": "tech",
        "coding": "tech",
        "food": "cooking",
        "recipes": "cooking",
        "productivity": "self improvement",
        "mindset": "self improvement",
        "habits": "self improvement"
    }

    resolved_key = alias_map.get(niche_lower, niche_lower)
    
    # Check if direct match in CREATOR_NICHE_MAP
    if resolved_key in CREATOR_NICHE_MAP:
        data = CREATOR_NICHE_MAP[resolved_key]
        return {
            "niche": niche.title(),
            "target_audience": f"People interested in {niche}",
            "subreddits": data["subreddits"],
            "x_queries": data["x_queries"],
            "x_handles": data["x_handles"],
            "blog_tags": data["blog_tags"],
            "news_queries": data["news_queries"],
            "viral_angles": data["viral_angles"]
        }

    # Partial match
    matched = None
    for k, v in CREATOR_NICHE_MAP.items():
        if k in niche_lower or any(word in k for word in clean_words):
            matched = v
            break

    if matched:
        return {
            "niche": niche.title(),
            "target_audience": f"Audience and enthusiasts focused on {niche}",
            "subreddits": matched["subreddits"],
            "x_queries": [f"{niche} viral tips", f"{niche} mistakes to avoid"] + matched["x_queries"][:3],
            "x_handles": matched["x_handles"],
            "blog_tags": [niche_lower.replace(" ", "-")] + matched["blog_tags"][:3],
            "news_queries": [f"{niche} trends", f"{niche} guide"] + matched["news_queries"][:2],
            "viral_angles": [
                f"The brutal truth about {niche} nobody is talking about",
                f"3 beginner mistakes that are ruining your results in {niche}",
                f"How top creators achieve 10x better results in {niche}",
                f"Step-by-step 30-day blueprint for {niche}"
            ]
        }

    # Dynamic fallback for entirely unique niche
    inferred_subreddits = [w.capitalize() for w in clean_words[:3]]
    inferred_subreddits.extend(["AskReddit", "LifeProTips", "explainlikeimfive", "todayilearned", "popular"])
    
    return {
        "niche": niche.title(),
        "target_audience": f"Creators, enthusiasts, and beginners in {niche}",
        "subreddits": inferred_subreddits[:6],
        "x_queries": [
            f"{niche} viral tips",
            f"{niche} mistakes to avoid",
            f"how to get started with {niche}",
            f"best {niche} routine or framework"
        ],
        "x_handles": ["OpenAI", "AliAbdaal", "AlexHormozi", "MKBHD"],
        "blog_tags": clean_words[:4] if clean_words else ["lifestyle", "trends"],
        "news_queries": [f"{niche} trends 2026", f"{niche} breakthrough", f"{niche} beginner guide"],
        "viral_angles": [
            f"The #1 mistake people make with {niche} (and the instant fix)",
            f"The contrarian truth about {niche} that gurus won't tell you",
            f"How I went from beginner to pro in {niche} in 60 days",
            f"3 secret tools & resources for {niche} that feel illegal to know"
        ]
    }


def discover_niche_sources(niche: str, api_key: str = "") -> Dict[str, Any]:
    """
    Given any creator niche (e.g. Skincare, Fashion, Workout, Fatloss, Business, Tech),
    query Gemini to dynamically discover active subreddits, X creator accounts & queries,
    blog feeds, and viral angles. Smoothly falls back to the creator knowledge base if needed.
    """
    if not niche or not niche.strip():
        niche = "Skincare"

    clean_niche = niche.strip()
    effective_api_key = api_key or config.GEMINI_API_KEY
    if not effective_api_key:
        return _match_fallback_niche(clean_niche)

    try:
        client = genai.Client(api_key=effective_api_key)
        prompt = f"""You are an elite viral content intelligence agent for digital creators.
A creator entered their niche: "{clean_niche}".

Intelligently determine:
1. subreddits: 6 to 8 exact, highly active, real Subreddit community names (without 'r/') where viral discussions, debates, and questions happen for this exact niche (e.g., if niche is 'Skincare' -> ['SkincareAddiction', 'AsianBeauty', '30PlusSkinCare', 'acne', 'DermatologyQuestions']).
2. x_queries: 4 to 6 high-signal Twitter/X search queries or hashtags to find viral tweets/threads in this niche.
3. x_handles: 4 to 6 influential creators, thought leaders, or authority accounts on X in this niche (without '@').
4. blog_tags: 4 to 6 topic tags for Medium, Dev.to, or Google News.
5. news_queries: 3 to 5 search phrases for Google News RSS or industry publications.
6. target_audience: A 1-sentence description of the target viewer/consumer.
7. viral_angles: 4 provocative, high-retention angles/hooks suited for this niche.

Respond with ONLY a valid JSON object matching this schema:
{{
  "niche": "{clean_niche}",
  "target_audience": "string",
  "subreddits": ["string"],
  "x_queries": ["string"],
  "x_handles": ["string"],
  "blog_tags": ["string"],
  "news_queries": ["string"],
  "viral_angles": ["string"]
}}
"""
        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "temperature": 0.4
            }
        )
        data = json.loads(response.text)
        
        if not data.get("subreddits") or len(data["subreddits"]) == 0:
            fallback = _match_fallback_niche(clean_niche)
            data["subreddits"] = fallback["subreddits"]
        if not data.get("x_queries"):
            fallback = _match_fallback_niche(clean_niche)
            data["x_queries"] = fallback["x_queries"]
            
        data["subreddits"] = [re.sub(r"^r/", "", s).strip() for s in data["subreddits"] if s.strip()]
        data["x_handles"] = [re.sub(r"^@", "", h).strip() for h in data.get("x_handles", []) if h.strip()]

        return data
    except Exception as e:
        print(f"  [NicheDiscovery] Using creator knowledge base fallback for '{clean_niche}' ({e})")
        return _match_fallback_niche(clean_niche)
