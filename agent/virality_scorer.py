"""
Virality Scoring & Pattern Analysis Engine:
Scores, normalizes, evaluates multi-dimensional virality factors,
and classifies viral patterns across Reddit, X, and Blog sources.
"""
import math
import re
from typing import List, Dict, Any, Tuple

# High-potency viral keyword triggers
HOOK_POWER_WORDS = {
    "secret", "mistake", "stop", "never", "always", "truth", "exposed", "hack",
    "blueprint", "framework", "roadmap", "insane", "free", "warning", "ruined",
    "dead", "replace", "cheat", "rule", "unpopular", "lies", "nobody", "how to",
    "changed my life", "game changer", "don't do this", "steal this", "10x", "ai"
}

CONTROVERSY_WORDS = {
    "overrated", "underrated", "scam", "waste", "toxic", "worst", "unpopular opinion",
    "hate", "threat", "destroy", "fight", "failed", "bs", "hype", "banned", "killed"
}

UTILITY_WORDS = {
    "guide", "tutorial", "tool", "stack", "prompt", "template", "workflow", "checklist",
    "system", "automation", "step by step", "tips", "resources", "repo", "library"
}


def _compute_reddit_raw(post: Dict[str, Any]) -> float:
    score = post.get("score", 0)
    comments = post.get("comments", 0)
    ratio = post.get("upvote_ratio", 0.9)
    # High comment density relative to score often indicates high discussion/debate
    return (score * 0.75 + comments * 0.8) * max(0.5, ratio)


def _compute_x_raw(tweet: Dict[str, Any]) -> float:
    likes = tweet.get("likes", 0)
    retweets = tweet.get("retweets", 0)
    replies = tweet.get("replies", 0)
    return likes * 0.5 + retweets * 2.0 + replies * 1.5


def _compute_blog_raw(article: Dict[str, Any]) -> float:
    score = article.get("score", 0)
    comments = article.get("comments", 0)
    return score * 0.6 + comments * 2.5


def _analyze_hook_strength(text: str) -> int:
    text_lower = text.lower()
    score = 45  # baseline
    
    # Presence of power words
    for word in HOOK_POWER_WORDS:
        if word in text_lower:
            score += 8
            
    # Numbers (e.g. 5 tools, 30 days, $10k)
    if re.search(r"\b\d+([km$%])?\b", text_lower):
        score += 10
        
    # Question or colon structure
    if "?" in text or ":" in text:
        score += 6
        
    return min(99, max(20, score))


def _analyze_controversy_factor(post: Dict[str, Any], text: str) -> int:
    text_lower = text.lower()
    score = 30
    
    # Check words
    for word in CONTROVERSY_WORDS:
        if word in text_lower:
            score += 15
            
    # Check comment ratio
    comments = post.get("comments", 0)
    likes = post.get("score", 0) or post.get("likes", 0)
    if likes > 0 and (comments / likes) > 0.15:
        score += 25
        
    return min(98, max(15, score))


def _analyze_utility_score(text: str) -> int:
    text_lower = text.lower()
    score = 40
    for word in UTILITY_WORDS:
        if word in text_lower:
            score += 12
    return min(98, max(20, score))


def _classify_viral_pattern(text: str, controversy: int, utility: int, hook_score: int) -> str:
    text_lower = text.lower()
    if controversy > 65 or any(w in text_lower for w in ["unpopular", "myth", "stop", "worst", "hate"]):
        return "🔥 Contrarian Truth / Myth Buster"
    elif utility > 65 or any(w in text_lower for w in ["template", "tools", "stack", "free", "resource"]):
        return "💎 Goldmine Resource / Tool Stack"
    elif any(w in text_lower for w in ["how to", "guide", "roadmap", "step by step", "blueprint"]):
        return "🗺️ Actionable Step-by-Step Blueprint"
    elif any(w in text_lower for w in ["failed", "lost", "mistake", "warning", "lesson"]):
        return "⚠️ Warning / Costly Mistake Teardown"
    elif any(w in text_lower for w in ["breakthrough", "future", "new", "released", "announced"]):
        return "⚡ Emerging Alpha / Breaking Shift"
    else:
        return "🎯 High-Engagement Framework"


def process_and_rank_trends(
    reddit_posts: List[Dict[str, Any]],
    x_tweets: List[Dict[str, Any]],
    blog_articles: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Process, score, and rank all raw posts from all 3 sources.
    Returns categorized top trends and virality matrix.
    """
    all_items = []
    
    # Process Reddit
    for p in reddit_posts:
        raw_score = _compute_reddit_raw(p)
        text = p.get("title", "")
        hook_potency = _analyze_hook_strength(text)
        controversy = _analyze_controversy_factor(p, text)
        utility = _analyze_utility_score(text)
        pattern = _classify_viral_pattern(text, controversy, utility, hook_potency)
        
        item = {
            **p,
            "raw_virality": raw_score,
            "hook_potency": hook_potency,
            "controversy_factor": controversy,
            "utility_score": utility,
            "viral_pattern": pattern,
            "display_title": text,
            "display_metric": f"⬆️ {p.get('score', 0):,} upvotes · 💬 {p.get('comments', 0):,} comments",
            "source_badge": f"Reddit · r/{p.get('subreddit', 'all')}"
        }
        all_items.append(item)
        
    # Process X (Twitter)
    for tw in x_tweets:
        raw_score = _compute_x_raw(tw)
        text = tw.get("text", "")
        hook_potency = _analyze_hook_strength(text)
        controversy = _analyze_controversy_factor(tw, text)
        utility = _analyze_utility_score(text)
        pattern = _classify_viral_pattern(text, controversy, utility, hook_potency)
        
        item = {
            **tw,
            "raw_virality": raw_score,
            "hook_potency": hook_potency,
            "controversy_factor": controversy,
            "utility_score": utility,
            "viral_pattern": pattern,
            "display_title": text[:140] + ("..." if len(text) > 140 else ""),
            "display_metric": f"❤️ {tw.get('likes', 0):,} likes · 🔁 {tw.get('retweets', 0):,} reposts",
            "source_badge": f"X · @{tw.get('handle', 'creator')}"
        }
        all_items.append(item)
        
    # Process Blogs
    for b in blog_articles:
        raw_score = _compute_blog_raw(b)
        text = b.get("title", "")
        hook_potency = _analyze_hook_strength(text)
        controversy = _analyze_controversy_factor(b, text)
        utility = _analyze_utility_score(text)
        pattern = _classify_viral_pattern(text, controversy, utility, hook_potency)
        
        item = {
            **b,
            "raw_virality": raw_score,
            "hook_potency": hook_potency,
            "controversy_factor": controversy,
            "utility_score": utility,
            "viral_pattern": pattern,
            "display_title": text,
            "display_metric": f"📰 {b.get('score', 0):,} reads · {b.get('platform', 'News')}",
            "source_badge": f"Blog · {b.get('publication', 'Publication')}"
        }
        all_items.append(item)
        
    if not all_items:
        return {
            "top_trends": [],
            "source_breakdown": {"reddit": 0, "x": 0, "blog": 0},
            "highest_virality_score": 0
        }
        
    # Normalize scores 0 to 100 using log scaling to handle exponential viral spikes smoothly
    max_raw = max((i["raw_virality"] for i in all_items), default=1)
    if max_raw <= 0:
        max_raw = 1
        
    for item in all_items:
        # Combined weighted score
        normalized_raw = (item["raw_virality"] / max_raw) * 70
        bonus = (item["hook_potency"] * 0.15) + (item["utility_score"] * 0.15)
        final_score = round(min(99.0, max(25.0, normalized_raw + bonus)), 1)
        item["virality_score"] = final_score
        
    # Sort descending by virality score
    all_items.sort(key=lambda x: x["virality_score"], reverse=True)
    
    top_items = all_items[:35]
    
    return {
        "top_trends": top_items,
        "source_breakdown": {
            "reddit": len([i for i in all_items if i["source"] == "reddit"]),
            "x": len([i for i in all_items if i["source"] == "x"]),
            "blog": len([i for i in all_items if i["source"] == "blog"])
        },
        "total_scanned": len(all_items),
        "highest_virality_score": top_items[0]["virality_score"] if top_items else 0
    }
