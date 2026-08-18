"""
Reddit Scraper Engine:
Dynamically fetches trending and viral posts from discovered subreddits
and search queries using Reddit JSON APIs with old.reddit HTML fallback.
"""
import asyncio
import random
import re
import certifi
import requests
from html import unescape
from typing import List, Dict, Any, Callable, Optional
from concurrent.futures import ThreadPoolExecutor

import config


def _clean_text(text: str) -> str:
    """Strip HTML tags and normalize whitespace."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", "", text)
    text = unescape(text)
    return " ".join(text.split())


def _fetch_subreddit_json(subreddit: str, mode: str = "hot", limit: int = 15) -> List[Dict[str, Any]]:
    """
    Fetch posts via Reddit JSON endpoint.
    """
    posts = []
    clean_sub = re.sub(r"^r/", "", subreddit.strip())
    url = f"https://www.reddit.com/r/{clean_sub}/{mode}.json?limit={limit}"
    
    headers = {
        "User-Agent": random.choice(config.USER_AGENTS),
        "Accept": "application/json"
    }

    try:
        resp = requests.get(url, headers=headers, timeout=config.REQUEST_TIMEOUT, verify=certifi.where())
        if resp.status_code == 200:
            data = resp.json()
            children = data.get("data", {}).get("children", [])
            for item in children:
                pdata = item.get("data", {})
                if pdata.get("stickied") or pdata.get("is_ad"):
                    continue
                
                title = pdata.get("title", "").strip()
                if not title:
                    continue
                    
                permalink = pdata.get("permalink", "")
                post_url = f"https://www.reddit.com{permalink}" if permalink else pdata.get("url", "")
                
                score = pdata.get("score", 0)
                num_comments = pdata.get("num_comments", 0)
                upvote_ratio = pdata.get("upvote_ratio", 1.0)
                flair = pdata.get("link_flair_text", "")
                selftext = pdata.get("selftext", "")
                snippet = selftext[:250].replace("\n", " ").strip() if selftext else ""
                
                posts.append({
                    "id": pdata.get("id", f"reddit_{random.randint(1000,9999)}"),
                    "source": "reddit",
                    "subreddit": clean_sub,
                    "title": title,
                    "url": post_url,
                    "score": score,
                    "comments": num_comments,
                    "upvote_ratio": upvote_ratio,
                    "flair": flair or "Discussion",
                    "author": pdata.get("author", "anonymous"),
                    "snippet": snippet,
                    "created_utc": pdata.get("created_utc", 0)
                })
        else:
            # Fallback to old.reddit HTML
            posts.extend(_fetch_old_reddit_html(clean_sub, limit=limit))
    except Exception as e:
        # Fallback to old.reddit HTML on connection/SSL issues
        try:
            posts.extend(_fetch_old_reddit_html(clean_sub, limit=limit))
        except Exception:
            pass
            
    return posts


def _fetch_reddit_search(query: str, limit: int = 15) -> List[Dict[str, Any]]:
    """
    Search Reddit globally for the niche query.
    """
    posts = []
    url = f"https://www.reddit.com/search.json?q={requests.utils.quote(query)}&sort=top&t=month&limit={limit}"
    headers = {
        "User-Agent": random.choice(config.USER_AGENTS),
        "Accept": "application/json"
    }
    try:
        resp = requests.get(url, headers=headers, timeout=config.REQUEST_TIMEOUT, verify=certifi.where())
        if resp.status_code == 200:
            data = resp.json()
            for item in data.get("data", {}).get("children", []):
                pdata = item.get("data", {})
                title = pdata.get("title", "").strip()
                if not title:
                    continue
                permalink = pdata.get("permalink", "")
                post_url = f"https://www.reddit.com{permalink}" if permalink else pdata.get("url", "")
                posts.append({
                    "id": pdata.get("id", f"reddit_{random.randint(1000,9999)}"),
                    "source": "reddit",
                    "subreddit": pdata.get("subreddit", "reddit"),
                    "title": title,
                    "url": post_url,
                    "score": pdata.get("score", 0),
                    "comments": pdata.get("num_comments", 0),
                    "upvote_ratio": pdata.get("upvote_ratio", 1.0),
                    "flair": pdata.get("link_flair_text", "") or "Trending",
                    "author": pdata.get("author", "anonymous"),
                    "snippet": (pdata.get("selftext", "")[:250]).replace("\n", " ").strip(),
                    "created_utc": pdata.get("created_utc", 0)
                })
    except Exception:
        pass
    return posts


def _fetch_old_reddit_html(subreddit: str, limit: int = 15) -> List[Dict[str, Any]]:
    """
    Fallback HTML scraper for old.reddit.com.
    """
    posts = []
    url = f"https://old.reddit.com/r/{subreddit}/top/?sort=top&t=week"
    headers = {"User-Agent": random.choice(config.USER_AGENTS)}
    
    resp = requests.get(url, headers=headers, timeout=config.REQUEST_TIMEOUT, verify=certifi.where())
    if resp.status_code != 200:
        return posts
        
    html = resp.text
    for match in re.finditer(r'<div\s+class="[^"]*\bthing\b[^"]*\blink\b[^"]*"([^>]*)>', html):
        tag = match.group(0)
        pos = match.end()
        if 'data-promoted="true"' in tag:
            continue
            
        chunk = html[pos : pos + 4000]
        score_m = re.search(r'data-score="(-?\d+)"', tag)
        comments_m = re.search(r'data-comments-count="(\d+)"', tag)
        permalink_m = re.search(r'data-permalink="([^"]*)"', tag)
        title_m = re.search(r'<a[^>]*class="[^"]*title[^"]*"[^>]*>(.*?)</a>', chunk, re.DOTALL)
        
        if not title_m:
            continue
            
        title = _clean_text(title_m.group(1))
        score = int(score_m.group(1)) if score_m else 0
        comments = int(comments_m.group(1)) if comments_m else 0
        post_url = f"https://old.reddit.com{permalink_m.group(1)}" if permalink_m else f"https://old.reddit.com/r/{subreddit}"
        
        posts.append({
            "id": f"reddit_{random.randint(1000,9999)}",
            "source": "reddit",
            "subreddit": subreddit,
            "title": title,
            "url": post_url,
            "score": score,
            "comments": comments,
            "upvote_ratio": 0.92,
            "flair": "Top Week",
            "author": "reddit_user",
            "snippet": "",
            "created_utc": 0
        })
        if len(posts) >= limit:
            break
            
    return posts


async def scrape_reddit_for_niche(
    subreddits: List[str],
    niche_query: str = "",
    progress_callback: Optional[Callable] = None
) -> List[Dict[str, Any]]:
    """
    Asynchronously scrape top posts across all dynamically discovered subreddits
    and niche search queries.
    """
    all_posts = []
    seen_titles = set()
    
    if progress_callback:
        await progress_callback(f"🔎 Scanning {len(subreddits)} discovered subreddits for '{niche_query}'...")
        
    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor(max_workers=5) as executor:
        # Launch subreddit tasks
        tasks = []
        for sub in subreddits:
            tasks.append(loop.run_in_executor(executor, _fetch_subreddit_json, sub, "top", 12))
            tasks.append(loop.run_in_executor(executor, _fetch_subreddit_json, sub, "hot", 8))
            
        if niche_query:
            tasks.append(loop.run_in_executor(executor, _fetch_reddit_search, niche_query, 15))
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for res in results:
            if isinstance(res, list):
                for post in res:
                    title_norm = re.sub(r"\W+", "", post.get("title", "").lower())
                    if title_norm and title_norm not in seen_titles:
                        seen_titles.add(title_norm)
                        all_posts.append(post)
                        
    if progress_callback:
        await progress_callback(f"✓ Reddit scan complete: Found {len(all_posts)} trending posts across r/{', r/'.join(subreddits[:4])}...")
        
    return all_posts
