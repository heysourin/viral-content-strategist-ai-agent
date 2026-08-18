# TrendPulse 2.0 ⚡ — Intelligent Viral Content Idea Finder Agent

> An autonomous AI agent that dynamically discovers relevant Subreddits, Twitter/X creators & queries, and top blogs for **any niche**, scrapes viral discussions, analyzes virality patterns, and writes high-converting scripts.

---

## 🌟 Key Features

1. **Intelligent Dynamic Niche Discovery**:
   - Enter **any niche or topic** (e.g. *Biohacking*, *Personal Finance*, *SaaS Growth*, *AI Coding Tools*).
   - The agent dynamically identifies the most active **Subreddits**, **Twitter/X search queries & handles**, and **Publications/Blog feeds** without hardcoding.

2. **Multi-Source Scraping**:
   - **Reddit**: Scrapes hot/top discussions, upvote ratios, comment debates, and community pain points.
   - **Twitter / X**: Scrapes viral tweets, high-performing thread structures, and creator archetypes.
   - **Blogs & Publications**: Scrapes Google News RSS, Medium topics, Dev.to, and HackerNews discussions.

3. **Composite Virality Scoring Engine**:
   - Analyzes **Hook Potency**, **Controversy/Debate Factor**, and **Practical Utility Score**.
   - Classifies viral patterns (e.g. *Contrarian Truth*, *Costly Mistake Teardown*, *Goldmine Tool Stack*, *Step-by-Step Blueprint*).

4. **Multi-Format Content Studio**:
   - 📱 **Short-Form Video (TikTok / Reels / Shorts)**: 3-second spoken hook, visual cues, retention bridge, and call to action.
   - 🧵 **X (Twitter) Viral Threads**: Complete high-retention thread openers and breakdowns.
   - 💼 **LinkedIn Authority Posts**: Compelling storytelling hooks and discussion prompts.
   - 🎬 **YouTube Long-Form / Newsletters**: High-CTR title options and 3-act outlines.

5. **Hook Multiplier & Teleprompter Studio**:
   - 5 distinct psychological hook formulas for every idea.
   - Full word-for-word voiceover scripts with a built-in auto-scrolling **Teleprompter**.

6. **Next-Gen Glassmorphic UI**:
   - Real-time **Server-Sent Events (SSE)** radar streaming live agent thought steps.
   - 1-Click Export to **Markdown (.md)**, **Spreadsheet (.csv)**, or **JSON**.

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional) Configure Gemini API Key
Create a `.env` file or enter your API key directly in the web UI Settings drawer:
```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here
```
*(Note: TrendPulse 2.0 also includes a built-in Intelligent Heuristic AI Engine that generates high-converting viral packages out of the box even without an external API key!)*

### 3. Run the Agent Server
```bash
python3 app.py
```

Open your browser at:
👉 **[http://127.0.0.1:5001](http://127.0.0.1:5001)**

---

## 📂 Project Structure

```
viral-content-finder/
├── app.py                      # Flask server with real-time SSE streaming
├── config.py                   # Central settings & niche presets
├── requirements.txt            # Python dependencies
├── agent/
│   ├── niche_discovery.py      # Dynamic subreddit, X, and blog discovery
│   ├── virality_scorer.py      # Multi-dimensional virality scoring & clustering
│   └── idea_generator.py       # Multi-format content & teleprompter script studio
├── scrapers/
│   ├── reddit_scraper.py       # Dynamic Reddit scraper (JSON + HTML fallback)
│   ├── x_scraper.py            # Dynamic Twitter/X scraper
│   └── blog_scraper.py         # Google News RSS, Medium, Dev.to & HN scraper
├── static/
│   ├── style.css               # Obsidian glassmorphism stylesheet
│   └── app.js                  # Frontend controller & real-time SSE listener
└── templates/
    └── index.html              # Responsive web dashboard
```
# viral-content-strategist-ai-agent
