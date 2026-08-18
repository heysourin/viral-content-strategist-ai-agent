"""
TrendPulse 2.0 — Intelligent Viral Content Idea Finder Tool
Flask Server with Server-Sent Events (SSE) for Real-Time Agent Streaming.
"""
import asyncio
import json
import os
import sys
import threading
import time
from queue import Queue
from typing import Generator

from flask import Flask, render_template, request, Response, jsonify

import config
from agent.niche_discovery import discover_niche_sources
from scrapers.reddit_scraper import scrape_reddit_for_niche
from scrapers.x_scraper import scrape_x_for_niche
from scrapers.blog_scraper import scrape_blogs_for_niche
from agent.virality_scorer import process_and_rank_trends
from agent.idea_generator import generate_viral_content_ideas, generate_teleprompter_script

app = Flask(__name__)

# In-memory analysis cache for instant retrieval & exports
LAST_SCAN_CACHE = {}


@app.route("/")
def index():
    """Serve the main Viral Content Finder Dashboard."""
    return render_template("index.html", presets=config.NICHE_PRESETS, default_ideas_count=config.DEFAULT_IDEAS_COUNT)


@app.route("/api/presets")
def get_presets():
    """Return available niche presets."""
    return jsonify({"presets": config.NICHE_PRESETS})


@app.route("/api/scan/stream")
def scan_stream():
    """
    Server-Sent Events (SSE) endpoint:
    Streams live agent thought steps and scraping progress in real time,
    then delivers full scored trends and generated viral content packages.
    """
    niche = request.args.get("niche", "").strip() or "AI Tools & Automation"
    api_key = request.args.get("api_key", "").strip()

    def event_stream() -> Generator[str, None, None]:
        msg_queue = Queue()

        def _send(event_type: str, data: dict):
            msg_queue.put((event_type, data))

        def run_agent_pipeline():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            async def _progress(text: str, step_pct: int = 0):
                _send("progress", {"message": text, "percent": step_pct})

            async def _pipeline():
                try:
                    start_time = time.time()
                    
                    # --- Step 1: Niche Discovery ---
                    await _progress(f"🧠 AI Agent analyzing niche: '{niche}'...", 10)
                    discovery = discover_niche_sources(niche, api_key=api_key)
                    subreddits = discovery.get("subreddits", [])
                    x_queries = discovery.get("x_queries", [])
                    x_handles = discovery.get("x_handles", [])
                    blog_tags = discovery.get("blog_tags", [])
                    news_queries = discovery.get("news_queries", [])
                    target_audience = discovery.get("target_audience", "")
                    
                    _send("discovery_complete", {
                        "niche": niche,
                        "target_audience": target_audience,
                        "subreddits": subreddits,
                        "x_queries": x_queries,
                        "x_handles": x_handles,
                        "blog_tags": blog_tags,
                        "viral_angles": discovery.get("viral_angles", [])
                    })

                    # --- Step 2: Reddit Scraper ---
                    await _progress(f"🔎 Scanning Reddit discussions across r/{', r/'.join(subreddits[:4])}...", 28)
                    reddit_posts = await scrape_reddit_for_niche(
                        subreddits=subreddits,
                        niche_query=niche,
                        progress_callback=_progress
                    )

                    # --- Step 3: X (Twitter) Scraper ---
                    await _progress(f"🐦 Scanning X (Twitter) for viral creator hooks & threads...", 50)
                    x_tweets = await scrape_x_for_niche(
                        queries=x_queries,
                        handles=x_handles,
                        niche=niche,
                        progress_callback=_progress
                    )

                    # --- Step 4: Blog & Publication Scraper ---
                    await _progress(f"📰 Scanning Google News RSS, Medium & top publication feeds...", 70)
                    blog_articles = await scrape_blogs_for_niche(
                        news_queries=news_queries,
                        blog_tags=blog_tags,
                        niche=niche,
                        progress_callback=_progress
                    )

                    # --- Step 5: Virality Matrix & Trend Scoring ---
                    await _progress("⚡ Computing multi-dimensional virality matrix and clustering patterns...", 85)
                    trend_analysis = process_and_rank_trends(
                        reddit_posts=reddit_posts,
                        x_tweets=x_tweets,
                        blog_articles=blog_articles
                    )

                    # --- Step 6: AI Content Idea & Script Studio ---
                    await _progress("✨ AI generating transformative video concepts, hooks, and full scripts...", 92)
                    ideas = generate_viral_content_ideas(
                        niche=niche,
                        top_trends=trend_analysis.get("top_trends", []),
                        target_audience=target_audience,
                        count=config.DEFAULT_IDEAS_COUNT,
                        api_key=api_key
                    )

                    elapsed = round(time.time() - start_time, 2)
                    await _progress(f"✅ Intelligence scan finished in {elapsed}s! Found {trend_analysis.get('total_scanned', 0)} trends & {len(ideas)} viral concepts.", 100)

                    # Cache results
                    final_payload = {
                        "niche": niche,
                        "target_audience": target_audience,
                        "discovery": discovery,
                        "stats": {
                            "total_scanned": trend_analysis.get("total_scanned", 0),
                            "reddit_count": trend_analysis.get("source_breakdown", {}).get("reddit", 0),
                            "x_count": trend_analysis.get("source_breakdown", {}).get("x", 0),
                            "blog_count": trend_analysis.get("source_breakdown", {}).get("blog", 0),
                            "elapsed_seconds": elapsed
                        },
                        "top_trends": trend_analysis.get("top_trends", []),
                        "ideas": ideas
                    }
                    
                    global LAST_SCAN_CACHE
                    LAST_SCAN_CACHE = final_payload

                    _send("complete", final_payload)

                except Exception as e:
                    import traceback
                    traceback.print_exc()
                    _send("error", {"error": str(e)})

            loop.run_until_complete(_pipeline())
            loop.close()
            msg_queue.put(None)  # Sentinel to close stream

        # Launch pipeline thread
        t = threading.Thread(target=run_agent_pipeline, daemon=True)
        t.start()

        # Stream messages to client as SSE
        while True:
            item = msg_queue.get()
            if item is None:
                break
            event_type, payload = item
            yield f"event: {event_type}\ndata: {json.dumps(payload)}\n\n"

    return Response(event_stream(), mimetype="text/event-stream")


@app.route("/api/generate-script", methods=["POST"])
def expand_script():
    """Generate an expanded teleprompter voiceover script for an idea."""
    data = request.get_json() or {}
    idea = data.get("idea", {})
    api_key = data.get("api_key", "").strip()
    script = generate_teleprompter_script(idea, api_key=api_key)
    return jsonify({"status": "success", "script": script})


@app.route("/api/export", methods=["POST"])
def export_content():
    """Format and export the generated ideas as Markdown, JSON, or CSV."""
    data = request.get_json() or {}
    export_type = data.get("type", "markdown").lower()
    ideas = data.get("ideas", [])
    niche = data.get("niche", "Viral Content")

    if export_type == "json":
        return jsonify(ideas)

    if export_type == "csv":
        import io
        import csv
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Title", "Viral Angle", "Virality Score", "Primary Hook", "Duration", "Source", "Full Script"])
        for idea in ideas:
            writer.writerow([
                idea.get("title", ""),
                idea.get("viral_angle", ""),
                idea.get("virality_score", 0),
                idea.get("primary_hook", ""),
                idea.get("formats", {}).get("shorts", {}).get("estimated_duration", "45s"),
                idea.get("source_trend", {}).get("title", ""),
                idea.get("full_script", "").replace("\n", " ")
            ])
        return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition": f"attachment; filename=viral_ideas_{niche.replace(' ', '_')}.csv"})

    # Default: Markdown
    md_lines = [
        f"# ⚡ Viral Content Playbook: {niche}",
        f"*Generated by TrendPulse AI Agent on {time.strftime('%Y-%m-%d %H:%M:%S')}*\n",
        "---\n"
    ]
    for i, idea in enumerate(ideas, 1):
        md_lines.append(f"## {i}. {idea.get('title')}")
        md_lines.append(f"**Virality Score:** 🔥 {idea.get('virality_score')}/100 | **Angle:** {idea.get('viral_angle')}")
        md_lines.append(f"**Inspired By:** [{idea.get('source_trend', {}).get('badge')}] {idea.get('source_trend', {}).get('title')}\n")
        
        md_lines.append("### 🎯 5 Viral Hook Variations:")
        for h in idea.get("hooks", []):
            md_lines.append(f"- {h}")
        md_lines.append("")
        
        md_lines.append("### 📱 Short-Form Video Concept (TikTok / Reels / Shorts):")
        shorts = idea.get("formats", {}).get("shorts", {})
        md_lines.append(f"- **Spoken Hook:** \"{shorts.get('hook')}\"")
        md_lines.append(f"- **Visual Direction:** {shorts.get('visual_hook')}")
        md_lines.append(f"- **Retention Bridge:** {shorts.get('retention_bridge')}")
        md_lines.append(f"- **Call to Action:** {shorts.get('call_to_action')}")
        md_lines.append("")

        md_lines.append("### 🧵 X (Twitter) Viral Thread:")
        x_th = idea.get("formats", {}).get("x_thread", {})
        md_lines.append(f"**Opener:**\n{x_th.get('opener_tweet')}\n")
        for tw in x_th.get("tweets", []):
            md_lines.append(f"{tw}\n")
        md_lines.append(f"**Closer:**\n{x_th.get('closer_tweet')}\n")

        md_lines.append("### 🎙️ Full Voiceover Teleprompter Script:")
        md_lines.append("```")
        md_lines.append(idea.get("full_script", ""))
        md_lines.append("```\n")
        md_lines.append("---\n")

    return Response("\n".join(md_lines), mimetype="text/markdown", headers={"Content-Disposition": f"attachment; filename=viral_playbook_{niche.replace(' ', '_')}.md"})


if __name__ == "__main__":
    port = config.SERVER_PORT
    print(f"🚀 Starting Viral Content Finder Agent on http://127.0.0.1:{port}")
    app.run(host=config.SERVER_HOST, port=port, debug=config.DEBUG)
