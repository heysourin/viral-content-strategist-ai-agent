"""
AI Viral Content Idea & Script Studio:
Transforms raw viral trends into high-converting, multi-format content packages:
- Short-form Video Scripts (TikTok / Reels / Shorts)
- High-engagement X (Twitter) Threads
- LinkedIn Authority Posts
- YouTube Long-form Concepts
- 5-Type Hook Multiplier
- Full Teleprompter Voiceover Scripts
"""
import json
import random
import re
from typing import List, Dict, Any, Optional
from google import genai

import config


def _generate_fallback_ideas(niche: str, top_trends: List[Dict[str, Any]], count: int = 6) -> List[Dict[str, Any]]:
    """
    Intelligent heuristic fallback that synthesizes high-converting viral content ideas
    from the scraped trends across any creator niche (Skincare, Fashion, Workout, Fatloss, Business, Tech, etc.)
    without requiring an external API key.
    """
    ideas = []
    niche_title = niche.title()
    trends_pool = top_trends if top_trends else [
        {"display_title": f"The biggest mistake people make in {niche_title}", "source_badge": "Reddit · r/community", "virality_score": 94},
        {"display_title": f"New breakthrough method for {niche_title} in 2026", "source_badge": "X · @creator", "virality_score": 91},
        {"display_title": f"Why 90% of beginners fail at {niche_title} and how to fix it", "source_badge": "Blog · ExpertReview", "virality_score": 89}
    ]

    angles = [
        ("The Contrarian Truth", "Exposing why the traditional advice in this niche is costing you time, money, and results."),
        ("The 1% Secret Blueprint", "Deconstructing how top creators and authorities get 10x better results with half the effort."),
        ("The Costly Mistake Teardown", "Breaking down the single fatal mistake beginners make and the instant fix."),
        ("The Holy Grail Routine / Stack", "Sharing hidden gems, product dupes, and methods that feel illegal to know."),
        ("The 30-Day Step-by-Step Transformation", "Giving viewers a zero-fluff, actionable protocol to achieve tangible results."),
        ("The Emerging Trend Breakdown", "Explaining a rapid trend blowing up right now and how to capitalize on it first.")
    ]

    for i in range(min(count, len(angles))):
        trend = trends_pool[i % len(trends_pool)]
        trend_title = trend.get("display_title", f"Trending shift in {niche_title}")
        angle_name, angle_desc = angles[i]
        score = round(random.uniform(92.0, 98.5), 1)
        
        # Clean title for topic
        short_topic = re.sub(r"[^\w\s]", "", trend_title)[:50].strip()
        
        # 5 Alternate Hook Formulas tailored for creators
        hooks = [
            f"❌ Stop doing {short_topic} the hard way. Here is what top {niche_title} experts do instead:",
            f"🧠 99% of people get {short_topic} completely backwards. Here is the actual truth:",
            f"📊 I spent months testing {niche_title}. This one change made all the difference:",
            f"🤫 The hidden {niche_title} secret nobody is talking about (and it costs almost nothing):",
            f"🚀 If I had to start over in {niche_title} today, here is the exact 3-step routine I would follow:"
        ]
        
        idea_title = f"{angle_name}: {short_topic}"
        primary_hook = hooks[0]

        # Shorts Format
        shorts_content = {
            "hook": primary_hook,
            "visual_hook": "Fast cut to camera / holding up demonstration item / point to on-screen text",
            "body_beats": [
                f"1. The Problem: Why common advice around {short_topic} is failing you.",
                f"2. The Shift: The counter-intuitive method top creators in {niche_title} swear by.",
                f"3. The Protocol: Step 1: Eliminate the mistake. Step 2: Apply the proven alternative. Step 3: Track your results."
            ],
            "retention_bridge": "Wait, before you try this, there is ONE critical catch most people miss...",
            "call_to_action": f"Save this video for later and comment '{niche_title.upper()}' for the free guide!",
            "estimated_duration": "40-48 seconds"
        }

        # X Thread Format
        x_thread_content = {
            "opener_tweet": f"{primary_hook}\n\nA complete breakdown of what actually works in {niche_title} 🧵👇",
            "tweets": [
                f"1/ Most people fail at {short_topic} because they focus on complexity instead of consistency.\n\nHere is how to simplify it:",
                f"2/ Rule #1: Eliminate the common trap.\n\nStop over-complicating. Focus on the foundational 20% that produces 80% of results.",
                f"3/ Rule #2: Quality over quantity.\n\nConsistency with a simple routine always beats sporadic perfection.",
                f"4/ Rule #3: The feedback loop.\n\nTrack your progress weekly and make small adjustments instead of starting from scratch."
            ],
            "closer_tweet": f"If you found this valuable:\n1. Follow me for more daily {niche_title} insights.\n2. Repost the first tweet to help someone save time!"
        }

        # LinkedIn Format
        linkedin_content = {
            "headline_hook": f"The biggest myth in {niche_title} is that you need complicated routines. You don't. You need clarity.",
            "story_body": f"A major conversation recently caught fire around {short_topic}.\n\nThe consensus? People are overwhelmed by conflicting advice.\n\nHere is the 3-part framework that cuts through the noise:",
            "key_takeaways": [
                "Foundations beat fads every single time.",
                "Simplify your routine to what you can sustain for 6 months.",
                "Iterate based on real data, not emotional guesswork."
            ],
            "engagement_question": f"What's your biggest challenge when it comes to {niche_title}? Let me know below."
        }

        # YouTube Format
        youtube_content = {
            "title_options": [
                f"The Only {niche_title} Guide You Need in 2026",
                f"I Tested {short_topic} For 30 Days (Real Results)",
                f"Why Everyone Is Wrong About {short_topic}"
            ],
            "thumbnail_concept": f"Before/After or Right vs Wrong contrast. Bold 3-word text overlay: 'DO THIS INSTEAD'.",
            "structure": [
                "Act 1 (0:00 - 1:30): The Hook & The Common Mistake",
                "Act 2 (1:30 - 5:30): The Step-by-Step Transformation Breakdown",
                "Act 3 (5:30 - 8:00): Live Demonstration & Routine Checklist"
            ]
        }

        # Full Voiceover Script
        full_script = f"""[0:00 - 0:03] (Visual: Direct eye contact to camera, dynamic hand motion)
Spoken: "{primary_hook}"

[0:03 - 0:12] (Visual: Fast cut showcasing the common mistake or before state)
Spoken: "Here is the reality: Most people trying to improve at {niche_title} waste months doing things the hard way, because everyone is repeating outdated advice."

[0:12 - 0:24] (Visual: Clean on-screen text overlay with Step 1 and Step 2)
Spoken: "Here is the exact method you should use instead:
Number one: Cut out the fluff and focus purely on the core habit.
Number two: Follow the high-signal protocol used by the top 1%."

[0:24 - 0:38] (Visual: Slight zoom in, serious tone for retention peak)
Spoken: "Now, the most important part that almost everyone skips: You have to stay consistent for at least 14 days before changing your setup."

[0:38 - 0:45] (Visual: Point down, clean call to action card)
Spoken: "Save this video so you don't lose it, and follow for more {niche_title} breakdowns!"
"""

        ideas.append({
            "id": f"idea_{i+1}",
            "title": idea_title,
            "niche": niche_title,
            "virality_score": score,
            "viral_angle": angle_name,
            "angle_description": angle_desc,
            "primary_hook": primary_hook,
            "source_trend": {
                "title": trend_title,
                "badge": trend.get("source_badge", f"{niche_title} Discussion"),
                "url": trend.get("url", "#"),
                "pattern": trend.get("viral_pattern", "🔥 High-Engagement Trend")
            },
            "hooks": hooks,
            "formats": {
                "shorts": shorts_content,
                "x_thread": x_thread_content,
                "linkedin": linkedin_content,
                "youtube": youtube_content
            },
            "full_script": full_script
        })

    return ideas


def generate_viral_content_ideas(
    niche: str,
    top_trends: List[Dict[str, Any]],
    target_audience: str = "",
    count: int = config.DEFAULT_IDEAS_COUNT,
    api_key: str = ""
) -> List[Dict[str, Any]]:
    """
    Generate transformative viral content ideas using Gemini AI
    with structured multi-format scripts and fallback.
    """
    effective_api_key = api_key or config.GEMINI_API_KEY
    if not effective_api_key:
        return _generate_fallback_ideas(niche, top_trends, count)

    # Format trend context
    trend_snippets = []
    for i, t in enumerate(top_trends[:15], 1):
        source = t.get("source", "trend").upper()
        title = t.get("display_title", "")
        metric = t.get("display_metric", "")
        pattern = t.get("viral_pattern", "")
        trend_snippets.append(f"{i}. [{source}] {title} ({metric}) [Pattern: {pattern}]")

    trends_context = "\n".join(trend_snippets) if trend_snippets else f"Trending topics in {niche}"

    prompt = f"""You are a world-class viral content strategist and scriptwriter for digital creators.
A creator in the niche: "{niche}" wants high-converting viral content ideas.

TARGET AUDIENCE: {target_audience or f"Viewers, enthusiasts, and consumers interested in {niche}"}

=== SCRAPED TRENDING DATA (REDDIT, X, BLOGS) ===
{trends_context}

Generate exactly {count} TRANSFORMATIVE viral content idea packages for a creator in the "{niche}" niche.
Do NOT just summarize the news. Transform each trend into a high-converting, opinionated, educational, or contrarian concept designed to win high engagement, shares, saves, and follower conversion.

For EACH idea, provide:
1. "id": "idea_1", "idea_2", etc.
2. "title": Punchy, specific concept title for the "{niche}" niche.
3. "virality_score": An estimated virality score between 88.0 and 99.0 based on hook strength and audience curiosity.
4. "viral_angle": The specific psychological angle (e.g. "The Contrarian Truth", "The 1% Secret Routine", "The Costly Mistake Teardown", "The Holy Grail Product/Method").
5. "angle_description": 1 sentence explaining why this angle converts viewers.
6. "primary_hook": The single most viral 3-second spoken opening hook line.
7. "source_trend": {{
     "title": "Title of the inspiring trend from the data",
     "badge": "e.g. Reddit · r/Subreddit or X · @handle",
     "url": "URL if present or '#'",
     "pattern": "e.g. 🔥 Contrarian Truth"
   }}
8. "hooks": An array of 5 distinct hook formulas:
     [
       "❌ Negative / Warning Hook",
       "🧠 Contrarian Truth Hook",
       "📊 Shocking Statistic / Fact Hook",
       "🤫 Curiosity Gap / Secret Blueprint Hook",
       "🚀 3-Step Execution Hook"
     ]
9. "formats": {{
     "shorts": {{
       "hook": "Spoken hook",
       "visual_hook": "Visual cue / camera direction",
       "body_beats": ["Beat 1", "Beat 2", "Beat 3"],
       "retention_bridge": "Retention hook at second 15",
       "call_to_action": "Closing CTA",
       "estimated_duration": "45s"
     }},
     "x_thread": {{
       "opener_tweet": "Hook tweet with CTA",
       "tweets": ["Tweet 1", "Tweet 2", "Tweet 3", "Tweet 4"],
       "closer_tweet": "Closing bookmark/repost CTA"
     }},
     "linkedin": {{
       "headline_hook": "Opening lines",
       "story_body": "Story/Context breakdown",
       "key_takeaways": ["Takeaway 1", "Takeaway 2", "Takeaway 3"],
       "engagement_question": "Closing question to spark comments"
     }},
     "youtube": {{
       "title_options": ["Title 1", "Title 2", "Title 3"],
       "thumbnail_concept": "Visual description + text overlay",
       "structure": ["Act 1", "Act 2", "Act 3"]
     }}
   }}
10. "full_script": Complete word-for-word voiceover script with timecodes and camera/visual directions ready for teleprompter.

Return ONLY a valid JSON array of idea objects matching this structure.
"""

    try:
        client = genai.Client(api_key=effective_api_key)
        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "temperature": 0.6
            }
        )
        ideas = json.loads(response.text)
        if isinstance(ideas, dict) and "ideas" in ideas:
            ideas = ideas["ideas"]
        if isinstance(ideas, list) and len(ideas) > 0:
            return ideas
        return _generate_fallback_ideas(niche, top_trends, count)
    except Exception as e:
        print(f"  [IdeaGenerator] Using creator template generator for '{niche}' ({e})")
        return _generate_fallback_ideas(niche, top_trends, count)


def generate_teleprompter_script(idea: Dict[str, Any], api_key: str = "") -> str:
    """
    Generate an expanded, ultra-detailed word-for-word teleprompter script.
    """
    effective_api_key = api_key or config.GEMINI_API_KEY
    if not effective_api_key:
        return idea.get("full_script", "Script not available.")

    prompt = f"""Write an ultra-engaging, 60-second word-for-word short-form video script (for TikTok/Reels/Shorts) based on this concept:
Title: {idea.get('title')}
Hook: {idea.get('primary_hook')}
Angle: {idea.get('viral_angle')}

Include timecodes [0:00 - 0:03], visual & camera directions, vocal inflection cues, and an aggressive retention hook.
"""
    try:
        client = genai.Client(api_key=effective_api_key)
        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=prompt
        )
        return response.text.strip()
    except Exception:
        return idea.get("full_script", "Script generation fallback.")
