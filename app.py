import streamlit as st
# Page config must be the first Streamlit command
st.set_page_config(page_title="AI News Summarizer", layout="wide", initial_sidebar_state="expanded")
from typing import List, Dict, Any, Tuple, Optional
from pathlib import Path
import time
import pandas as pd
import feedparser
import hashlib
from io import BytesIO
from math import ceil

# AI News Summarizer - Streamlit App
#
# This file provides a Streamlit app that fetches RSS feeds, filters articles,
# summarizes via a Hugging Face pipeline, and displays results in a modern UI.

# Import TTS library
try:
    from gtts import gTTS
except ImportError:
    gTTS = None
    print("Warning: gTTS not installed. TTS feature will be disabled.")

# Import the HF transformers "pipeline" with a resilient fallback.
try:
    from transformers import pipeline
except Exception as _e:
    try:
        # Some installations expose pipelines in a submodule
        from transformers.pipelines import pipeline
    except Exception as e:
        pipeline = None
        print("Warning: could not import 'pipeline' from transformers; summarization will be disabled.", e)
from datetime import datetime
from bs4 import BeautifulSoup
from urllib.parse import quote_plus


# -------------------------------
# Configuration
# -------------------------------
NEWS_SOURCES: Dict[str, str] = {
    "BBC News": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "India Today": "https://www.indiatoday.in/rss/home",
    "The Hindu": "https://www.thehindu.com/rss/feeder/default.rdf",
    "NDTV": "https://feeds.feedburner.com/ndtvnews-top-stories",
}

CATEGORIES = ["All", "Politics", "Sports", "Technology", "Business", "India", "World"]

# Attempt to use external scraper/summarizer if they exist (do not break core logic)
try:
    from scraper import fetch_articles as external_fetch_articles
except Exception:
    external_fetch_articles = None

try:
    from ai_model import summarize_text as external_summarize_text
except Exception:
    external_summarize_text = None

# (Logos removed) We use plain text badges for sources to avoid external
# image dependencies and copyright concerns.

# Category keywords mapping to improve filtering accuracy
CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    "Sports": ["sport", "cricket", "football", "match", "tournament", "league", "score", "bat", "ball"],
    "Technology": ["tech", "technology", "ai", "software", "internet", "gadget", "startup", "apple", "google"],
    "Business": ["business", "market", "stock", "econom", "finance", "bank", "ipo", "revenue"],
    "India": ["india", "new delhi", "government", "union", "state", "minister"],
    "World": ["world", "united", "global", "international", "foreign", "climate", "conflict"],
}


# -------------------------------
# Styling (all CSS inside triple-quotes)
# -------------------------------
st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
        :root{
            --page-bg: #f6f8fb;
            --card-bg: #ffffff;
            --muted: #6b7280;
            --accent: #0ea5a4; /* teal */
            --accent-2: #2b8cff; /* blue */
            --soft-border: rgba(15,23,42,0.06);
            --wa-green: #25D366;
        }
        html, body, [data-testid="stAppViewContainer"] > .main { background: var(--page-bg); font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, Arial; color: #07203a; }
        .header { max-width:1100px; margin:18px auto; text-align:center; padding:18px 12px 6px 12px }
        .title { font-size:36px; font-weight:700; margin:0; color:#07203a }
        .subtitle { margin-top:6px; color:var(--muted); font-size:15px }
        .underline { width:140px; height:6px; background:linear-gradient(90deg, rgba(14,165,164,0.12), rgba(43,140,255,0.16)); margin:10px auto 0; border-radius:6px }
        .container { max-width:1100px; margin:12px auto 40px; padding:12px }
        .main-card { background: linear-gradient(180deg, rgba(255,255,255,0.6), rgba(255,255,255,0.8)); border-radius:12px; padding:18px; box-shadow: 0 8px 30px rgba(15,23,42,0.04); border:1px solid rgba(255,255,255,0.6) }
        .sidebar-block { background:var(--card-bg); border-radius:12px; padding:14px; margin-bottom:12px; border:1px solid var(--soft-border); box-shadow: 0 6px 18px rgba(15,23,42,0.03)}
        .sidebar-title { font-weight:700; color:#07203a; margin-bottom:8px; font-size:14px }
        .news-card { background:var(--card-bg); border-radius:16px; padding:16px; margin-bottom:18px; border:1px solid rgba(14,165,164,0.12); box-shadow: 0 12px 30px rgba(15,23,42,0.08);}
        .news-card:hover { transform: translateY(-6px); transition: all 0.16s cubic-bezier(.2,.8,.2,1) }
        .news-title { font-size:18px; font-weight:700; margin:0 0 6px 0; color:#07203a }
        .news-meta { font-size:12px; color:var(--muted); margin-bottom:8px }
        .news-summary { font-size:14px; color:#22313f; line-height:1.6; margin-bottom:8px }
        .card-divider { height:1px; background:linear-gradient(90deg,transparent, rgba(15,23,42,0.04), transparent); margin:12px 0 }
        .read-link { color: var(--accent-2); font-weight:600; text-decoration:none }
        /* improved WhatsApp share button (realistic, compact) */
        .wa-btn { display:inline-flex; align-items:center; gap:8px; background: linear-gradient(180deg, #25D366, #1DA851); color:#fff; padding:8px 10px; border-radius:14px; text-decoration:none; font-weight:700; font-size:13px; margin-left:8px; box-shadow: 0 8px 24px rgba(29,168,84,0.18); border:1px solid rgba(0,0,0,0.06); }
        .wa-btn .wa-icon { width:18px; height:18px; display:block; flex:0 0 18px }
        .wa-btn .wa-label { line-height:1; font-weight:700 }
        .wa-btn:hover { filter:brightness(.98); transform:translateY(-2px); transition: all .12s cubic-bezier(.2,.8,.2,1) }
        .stat-pill { background: linear-gradient(90deg, rgba(43,140,255,0.08), rgba(14,165,164,0.06)); padding:6px 10px; border-radius:999px; font-size:13px; color:#07203a }
        /* source/logo strip styles */
        .source-strip { background:#f3f4f6; padding:8px; margin:14px auto 4px; border-radius:10px; overflow:hidden; max-width:760px }
        .source-strip .logos { display:flex; gap:12px; align-items:center; justify-content:flex-start; transform:translateX(0); }
        .source-logo { background: #fff; border-radius:10px; padding:8px 14px; min-width:110px; text-align:center; border:1px solid rgba(15,23,42,0.04); font-weight:600; color:#0b2545; box-shadow: 0 6px 18px rgba(15,23,42,0.03); }
        .source-badge { display:inline-block; padding:10px 16px; border-radius:10px; background:linear-gradient(180deg, #ffffff, #f8fafc); color:#07203a; font-weight:700; border:1px solid rgba(15,23,42,0.04); text-decoration:none }
        .source-badge:hover { box-shadow:0 10px 30px rgba(2,6,23,0.08); transform:translateY(-4px); transition:all .18s cubic-bezier(.2,.8,.2,1) }
        @keyframes logo-slide { 0% { transform: translateX(0); } 50% { transform: translateX(-12%); } 100% { transform: translateX(0); } }
        .empty-box { background: #ffffff; border-radius:10px; padding:18px; border:1px solid var(--soft-border); color:var(--muted); text-align:center }
        @media (max-width:880px) { .title{font-size:22px} .news-title{font-size:16px} .news-card{padding:12px} }
        @media (max-width:520px) { .source-badge { min-width:72px; padding:8px 10px; font-size:13px } }
        </style>
        """,
        unsafe_allow_html=True,
)

hero_html = f"""
<div class="hero">
    <div class="hero-inner">
        <div class="title">AI News Summarizer 🇮🇳</div>
        <div class="tagline">Trusted news from BBC, India Today, NDTV and The Hindu, summarized by AI.</div>
        <div class="underline"></div>
    </div>
</div>
"""

# Premium search bar CSS (rounded-pill, shadow, icon)
st.markdown(
    """
    <style>
    .search-hero { max-width:1100px; margin:18px auto 6px; text-align:center; }
    .search-box { display:inline-block; width:720px; max-width:90%; position:relative; }
    .search-box input[placeholder] { width:100% !important; padding:14px 18px 14px 44px !important; border-radius:999px !important; border:1px solid rgba(15,23,42,0.06) !important; box-shadow: 0 6px 20px rgba(2,6,23,0.06); font-size:16px !important; background-color: #fff !important; transition: box-shadow .18s ease, transform .12s ease; }
    .search-box input[placeholder]:focus { outline: none; box-shadow: 0 10px 30px rgba(43,140,255,0.08); transform: translateY(-1px); }
    .search-icon { position:absolute; left:14px; top:50%; transform:translateY(-50%); font-size:18px; pointer-events:none }
    .reset-link { margin-left:12px; color:#0b2545; font-weight:700; background:none; border:none; cursor:pointer }
    .search-info { margin-top:8px; color:var(--muted); font-size:13px }
    @media (max-width:720px) { .search-box { width:92% } }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(hero_html, unsafe_allow_html=True)

# Plain-text source badges (no external or local logo images)
# We display the source names as styled badges to avoid copyright/logo issues.
source_names = ["BBC News", "India Today", "NDTV", "The Hindu"]
# Map to human-friendly homepages (not raw RSS URLs). These will be used
# for clickable badges that open the source homepage in a new tab.
SOURCE_HOMEPAGE = {
    "BBC News": "https://www.bbc.com",
    "India Today": "https://www.indiatoday.in",
    "NDTV": "https://www.ndtv.com",
    "The Hindu": "https://www.thehindu.com",
}

badges_html = "".join([
    f'<a class="source-badge" href="{SOURCE_HOMEPAGE.get(s, "#")}" target="_blank" rel="noopener">{s}</a>'
    for s in source_names
])

# Source badges removed to keep a compact header above the search bar


# -------------------------------
# Helper functions: Reading time & TTS
# -------------------------------
def calculate_reading_time(text: str, words_per_minute: int = 200) -> str:
    """Calculate estimated reading time based on word count."""
    if not text:
        return "< 1 min"
    word_count = len(text.split())
    minutes = ceil(word_count / words_per_minute)
    if minutes < 1:
        return "< 1 min"
    return f"{minutes} min" if minutes == 1 else f"{minutes} mins"


@st.cache_data
def generate_tts_audio(text: str) -> Optional[BytesIO]:
    """Generate TTS audio from text using gTTS. Cached by text hash."""
    if not text or gTTS is None:
        return None
    try:
        # Limit text to first 1000 characters to avoid long generation times
        text_to_speak = text[:1000]
        tts = gTTS(text=text_to_speak, lang='en', slow=False)
        audio_buffer = BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        return audio_buffer
    except Exception as e:
        print(f"TTS generation error: {e}")
        return None


# -------------------------------
# Caching / Model loader
# -------------------------------
@st.cache_resource
def load_summarizer_model(model_name: str = "sshleifer/distilbart-cnn-12-6"):
    try:
        pipe = pipeline("summarization", model=model_name)
        return pipe
    except Exception as e:
        st.error(f"Failed to load summarization model: {e}")
        return None


@st.cache_data(ttl=60 * 15)
def fetch_articles_cached(sources: Tuple[str, ...]) -> List[Dict[str, Any]]:
    """Fetch RSS entries for the given tuple of source keys.
    Returns a list of normalized article dicts.
    """
    articles: List[Dict[str, Any]] = []
    # If empty, fetch nothing
    if not sources:
        return articles

    for source_name in sources:
        rss_url = NEWS_SOURCES.get(source_name)
        if not rss_url:
            continue
        try:
            feed = feedparser.parse(rss_url)
        except Exception:
            continue

        entries = getattr(feed, "entries", []) or []
        for entry in entries:
            title = entry.get("title", "No title")
            link = entry.get("link", "")
            published = entry.get("published", entry.get("updated", ""))
            try:
                parsed = entry.get("published_parsed") or entry.get("updated_parsed")
                if parsed:
                    published = datetime(*parsed[:6]).isoformat(sep=" ", timespec="seconds")
            except Exception:
                pass

            # extract content safely
            content = entry.get("summary", entry.get("description", "")) or ""
            # clean HTML
            try:
                content = BeautifulSoup(content, "html.parser").get_text(separator=" ", strip=True)
            except Exception:
                pass

            tags = []
            if entry.get("tags"):
                try:
                    tags = [t.get("term", "").title() for t in entry.tags]
                except Exception:
                    tags = []

            articles.append({
                "title": title,
                "link": link,
                "published": published,
                "content": content,
                "source": source_name,
                "tags": tags,
            })

    return articles


# -------------------------------
# Helpers: category inference, filtering, summarization
# -------------------------------
def infer_category(article: Dict[str, Any]) -> str:
    txt = (article.get("title", "") + " " + article.get("content", "")).lower()
    if any(w in txt for w in ("sport", "cricket", "football", "olymp")):
        return "Sports"
    if any(w in txt for w in ("tech", "technology", "ai", "software")):
        return "Technology"
    if any(w in txt for w in ("business", "market", "stock", "econom")):
        return "Business"
    if "india" in txt or article.get("source") in {"India Today", "The Hindu", "NDTV"}:
        return "India"
    if any(w in txt for w in ("polit", "minister", "government", "election")):
        return "Politics"
    return "World"


def filter_articles(articles: List[Dict[str, Any]], keyword: str, category: str, source: str) -> List[Dict[str, Any]]:
    out = []
    kw = (keyword or "").strip().lower()
    cat = (category or "All")
    for a in articles:
        text = (a.get("title", "") + " " + a.get("content", "")).lower()
        # Source filter
        if source and source != "All" and a.get("source") != source:
            continue

        # Category filter using CATEGORY_KEYWORDS
        if cat and cat != "All":
            keys = CATEGORY_KEYWORDS.get(cat, [])
            if not any(k in text for k in keys):
                continue

        # Keyword filter (if provided)
        if kw:
            if kw in text:
                out.append(a)
        else:
            out.append(a)

    return out


def summarize_text(text: str, length_label: str, pipe) -> str:
    if not text:
        return ""
    length_map = {"Short": (20, 60), "Medium": (60, 120), "Long": (100, 240)}
    min_len, max_len = length_map.get(length_label, (60, 120))
    try:
        # If input is very short, return excerpt
        if len(text.split()) < 20:
            return text if len(text) < 400 else text[:400] + "..."
        if pipe is None:
            return (text[: max_len * 2] + "...") if len(text) > max_len * 2 else text
        res = pipe(text, max_length=max_len, min_length=min_len, do_sample=False)
        if isinstance(res, list) and res:
            return res[0].get("summary_text", "")
        return str(res)
    except Exception as e:
        st.warning(f"Summarization failed: {e}")
        return (text[:400] + "...") if len(text) > 400 else text


# -------------------------------
# UI: Sidebar controls
# -------------------------------
with st.sidebar:
    st.markdown('<div class="sidebar-block"><div class="sidebar-title">Filters & Settings</div>', unsafe_allow_html=True)
    if "ui_source" not in st.session_state:
        st.session_state.ui_source = "All"
    if "ui_category" not in st.session_state:
        st.session_state.ui_category = "All"
    if "ui_length" not in st.session_state:
        st.session_state.ui_length = "Medium"
    if "ui_keyword" not in st.session_state:
        st.session_state.ui_keyword = ""
    if "ui_limit" not in st.session_state:
        st.session_state.ui_limit = 10
    if "ui_run" not in st.session_state:
        st.session_state.ui_run = False

    st.markdown("<div style='margin-bottom:6px'><span class=\"sidebar-title\">🌐 Filters & Settings</span></div>", unsafe_allow_html=True)
    st.session_state.ui_source = st.selectbox("Source (All)", ["All"] + list(NEWS_SOURCES.keys()), index=0 if st.session_state.ui_source not in ["All"] + list(NEWS_SOURCES.keys()) else (["All"] + list(NEWS_SOURCES.keys())).index(st.session_state.ui_source), label_visibility="collapsed")
    st.session_state.ui_category = st.selectbox("Category (All)", CATEGORIES, index=0 if st.session_state.ui_category not in CATEGORIES else CATEGORIES.index(st.session_state.ui_category), label_visibility="collapsed")
    st.session_state.ui_length = st.selectbox("Summary length", ["Short", "Medium", "Long"], index={"Short":0,"Medium":1,"Long":2}[st.session_state.ui_length], label_visibility="collapsed")
    # Keyword input moved to main area for prominence. Keep a session_state default only.
    st.session_state.ui_limit = st.number_input("Max articles", min_value=1, max_value=50, value=int(st.session_state.ui_limit), step=1, label_visibility="collapsed")

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    summarize_btn = st.button("Summarize News")
    reset = st.button("Reset")
    st.markdown('</div>', unsafe_allow_html=True)

    if reset:
        st.session_state.ui_source = "All"
        st.session_state.ui_category = "All"
        st.session_state.ui_length = "Medium"
        st.session_state.ui_keyword = ""
        st.session_state.ui_limit = 10
        st.session_state.ui_run = False
        try:
            st.rerun()
        except Exception:
            pass

    if summarize_btn:
        st.session_state.ui_run = True


# -------------------------------
# Main layout and tabs
# -------------------------------
st.markdown('<div class="container"><div class="main-card">', unsafe_allow_html=True)

# Premium search container
def _clear_search():
    st.session_state.ui_keyword = ""

def _apply_chip(val: str):
    st.session_state.ui_keyword = val
    st.session_state.ui_run = True

# search row
st.markdown("<div style='display:flex; align-items:center; gap:10px;'>", unsafe_allow_html=True)
st.markdown("<div class='search-box' style='flex:1; position:relative;'>", unsafe_allow_html=True)
st.text_input("", value=st.session_state.get("ui_keyword", ""), placeholder="Search by keyword (e.g., budget, cricket, AI...)", key="ui_keyword", label_visibility="collapsed")
st.markdown("<span class='search-icon'>🔍</span>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# clear/pill action (shows only when keyword is active)
if st.session_state.get("ui_keyword"):
    st.markdown("<div style='margin-left:6px;'>", unsafe_allow_html=True)
    st.button("✖ Clear", key="clear_search", on_click=_clear_search)
    st.markdown("</div>", unsafe_allow_html=True)
else:
    st.markdown("<div style='width:82px'></div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# info
if st.session_state.get("ui_keyword"):
    st.markdown(f"<div class='search-info' style='margin-top:8px'>Showing results for: <strong>{st.session_state.get('ui_keyword')}</strong></div>", unsafe_allow_html=True)
tab1, tab2, tab3 = st.tabs(["Summaries", "Original Snippets", "Table View"])

display_results: List[Dict[str, Any]] = []


def _fetch_and_prepare() -> List[Dict[str, Any]]:
    """Fetch articles from selected sources and apply initial filters."""
    # Determine selected sources
    if st.session_state.ui_source == "All":
        sel = tuple(NEWS_SOURCES.keys())
    else:
        sel = (st.session_state.ui_source,)

    # Prepare feed info (do not show raw URLs to users). Print to console for debugging only.
    feed_info = ", ".join([f"{s} ({NEWS_SOURCES.get(s,'no-url')})" for s in sel])
    # Avoid showing raw feed URLs in the UI; log to console instead.
    print(f"Fetching feeds: {feed_info}")

    try:
        # Prefer external fetch_articles() if available (from scraper.py)
        if external_fetch_articles:
            # external_fetch_articles may expect a list
            articles = external_fetch_articles(list(sel))
        else:
            articles = fetch_articles_cached(sel)
    except Exception as e:
        st.error(f"Failed to fetch feeds: {e}")
        return []

    # Filter
    filtered = filter_articles(articles, st.session_state.ui_keyword, st.session_state.ui_category, st.session_state.ui_source)
    return filtered


# Tab: Summaries
with tab1:
    if not st.session_state.ui_run:
        st.info("Click 'Summarize News' in the sidebar to fetch the latest feeds and generate AI summaries.")
    else:
        with st.spinner("Fetching latest news and generating AI summaries…"):
            articles = _fetch_and_prepare()
            # If a keyword was provided but no articles matched, show a specific warning
            if st.session_state.ui_keyword and not articles:
                st.warning("No news found for this keyword. Try a different word.")
            elif not articles:
                st.warning("No articles found for the selected filters.")
            else:
                # limit and summarize
                articles = articles[: st.session_state.ui_limit]
                pipe = load_summarizer_model()
                # prefer external summarize_text from ai_model.py when present
                summarizer_fn = external_summarize_text if external_summarize_text is not None else summarize_text
                rows = []
                start_t = time.time()
                for art in articles:
                    try:
                        summ = summarize_text(art.get("content",""), st.session_state.ui_length, pipe)
                    except Exception as e:
                        summ = (art.get("content","")[:300] + "...") if art.get("content") else ""

                    display = {
                        "title": art.get("title"),
                        "summary": summ,
                        "source": art.get("source"),
                        "published": art.get("published"),
                        "link": art.get("link"),
                        "category": art.get("category", infer_category(art)),
                    }
                    rows.append(display)

                elapsed = time.time() - start_t
                display_results = rows

                # Top summary row (filters + stats)
                colL, colR = st.columns([3,1])
                with colL:
                    st.markdown(f"**Filters:** Source = **{st.session_state.ui_source}**, Category = **{st.session_state.ui_category}**")
                    # If keyword is present, show an info line about the keyword filter
                    if st.session_state.ui_keyword:
                        st.info(f"Showing {len(display_results)} articles for keyword: '{st.session_state.ui_keyword}'")
                with colR:
                    st.markdown(f"**Showing {len(display_results)} summarized articles**")
                    st.markdown(f"<small style='color:var(--muted)'>Time: {elapsed:.1f}s</small>", unsafe_allow_html=True)

                # render cards
                for idx, display in enumerate(display_results):
                    # Calculate reading time
                    reading_time = calculate_reading_time(display.get('summary', ''))
                    
                    # prepare WhatsApp share link including a short summary snippet
                    snippet = (display.get('summary') or '').strip()
                    if len(snippet) > 140:
                        snippet = snippet[:137].rsplit(' ', 1)[0] + '...'
                    # sanitize quotes to avoid breaking the URL encoding
                    snippet = snippet.replace('"', '').replace("'", "")
                    msg = f"{display.get('title','')} — {snippet} Read more: {display.get('link','')}"
                    wa_url = f"https://wa.me/?text={quote_plus(msg)}"
                    
                    # improved WhatsApp button with inline SVG icon and label
                    st.markdown(
                        f"""
                        <div class="news-card">
                            <div class="news-title">{display['title']}</div>
                            <div class="news-meta">📌 {display['source']} &nbsp; • &nbsp; 🕒 {display.get('published','')} &nbsp; • &nbsp; ⏱️ {reading_time} &nbsp; • &nbsp; {display.get('category','')}</div>
                            <div class="news-summary">{display['summary']}</div>
                            <div class="card-divider"></div>
                            <div style="display:flex; justify-content:space-between; align-items:center; gap:12px;">
                                <a class="read-link" target="_blank" href="{display['link']}">Read full article 🔗</a>
                                <div style="display:flex; gap:8px; align-items:center;">
                                    <a class="wa-btn" target="_blank" href="{wa_url}" title="Share on WhatsApp" aria-label="Share on WhatsApp">
                                        <svg class="wa-icon" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                                            <path fill="#ffffff" d="M12 2.04a9.96 9.96 0 0 0-8.06 4.18A9.96 9.96 0 0 0 2 14.5c0 1.77.46 3.43 1.33 4.9L2 22l2.7-1.06A9.96 9.96 0 0 0 12 22c5.52 0 10-4.48 10-10S17.52 2 12 2.04zm.02 16.2c-1.2 0-2.38-.32-3.42-.92l-.25-.14-1.65.65.63-1.61-.16-.28A6.98 6.98 0 0 1 5.6 10.7c0-3.86 3.14-7 7-7 1.86 0 3.56.72 4.84 1.9a6.82 6.82 0 0 1-4.95 12.64z"/>
                                            <path fill="#ffffff" d="M17.6 14.2c-.26-.13-1.55-.77-1.79-.86-.24-.09-.42-.13-.6.13-.18.26-.7.86-.86 1.03-.16.16-.31.18-.57.06-.26-.13-1.09-.4-2.08-1.3-.77-.69-1.29-1.55-1.44-1.81-.15-.26-.02-.39.11-.52.11-.11.26-.31.39-.46.13-.15.17-.26.26-.43.09-.16.04-.31-.02-.44-.06-.13-.6-1.43-.82-1.95-.21-.51-.43-.44-.6-.45l-.5-.01c-.17 0-.44.06-.67.32-.24.26-.92.9-.92 2.2 0 1.3.94 2.56 1.07 2.74.13.18 1.84 2.92 4.45 3.98 3.02 1.24 3.02.83 3.56.78.54-.05 1.76-.72 2.01-1.41.25-.69.25-1.28.18-1.41-.07-.13-.24-.2-.5-.33z"/>
                                        </svg>
                                        <span class="wa-label">Share</span>
                                    </a>
                                </div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    
                    # TTS button and audio player
                    if gTTS is not None:
                        col_listen, col_empty = st.columns([1, 4])
                        with col_listen:
                            if st.button(f"🔊 Listen", key=f"listen_btn_{idx}", help="Listen to the summary"):
                                audio_data = generate_tts_audio(display.get('summary', ''))
                                if audio_data:
                                    st.audio(audio_data, format="audio/mp3")
                                else:
                                    st.warning("Unable to generate audio for this summary.")


                # CSV download (preserve existing logic)
                if display_results:
                    df = pd.DataFrame(display_results)
                    csv = df.to_csv(index=False)
                    st.download_button(label="Download CSV", data=csv, file_name="summaries.csv", mime="text/csv")


# Tab: Original Snippets
with tab2:
    if not st.session_state.ui_run:
        st.info("No content - click 'Summarize News' to fetch original snippets.")
    else:
        articles = _fetch_and_prepare()
        if not articles:
            st.warning("No original snippets available.")
        else:
            for art in articles[: st.session_state.ui_limit]:
                title = art.get("title")
                pub = art.get("published")
                with st.expander(f"{title} — {pub}"):
                    st.write(art.get("content") or "No content")
                    st.markdown(f"[Open original article]({art.get('link','#')})")


# Tab: All Articles (compact)
with tab3:
    # Table View
    articles_table = _fetch_and_prepare() if st.session_state.ui_run else []
    if not articles_table:
        st.info("No articles to show in table view.")
    else:
        df_table = pd.DataFrame([{"title": a.get("title"), "source": a.get("source"), "published": a.get("published"), "link": a.get("link")} for a in articles_table[: st.session_state.ui_limit]])
        st.dataframe(df_table)

st.markdown('</div></div>', unsafe_allow_html=True)

