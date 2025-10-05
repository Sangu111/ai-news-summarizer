import streamlit as st
import pandas as pd
import feedparser
from transformers import pipeline

# -------------------------------
# Page Config
# -------------------------------
st.set_page_config(
    page_title="AI News Summarizer",
    page_icon="📰",
    layout="wide"
)

# -------------------------------
# Custom CSS for Styling
# -------------------------------
st.markdown(
    """
    <style>
    .main { background-color: #f8f9fa; }
    .card {
        background-color: white;
        padding: 15px;
        border-radius: 12px;
        margin-bottom: 15px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    .title {
        font-size: 20px;
        font-weight: 600;
        color: #2c3e50;
    }
    .summary {
        font-size: 15px;
        color: #555;
        margin-top: 8px;
    }
    a {
        text-decoration: none;
        color: #3498db;
    }
    /* 👇 Add this block to fix title visibility */
    h1 {
        text-align: center;
        color: #2E86C1 !important;
        font-weight: 700;
        margin-top: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# -------------------------------
# Sidebar
# -------------------------------
st.sidebar.title("⚙️ Settings")
keyword = st.sidebar.text_input("🔎 Search News by Keyword")
article_limit = st.sidebar.slider("Number of Articles", 1, 20, 5)

# -------------------------------
# Main Title
# -------------------------------
st.title("📰 AI News Summarizer")
st.markdown("#### Get concise summaries of the latest BBC News articles using AI ")
st.write("---")


# -------------------------------
# Load Summarization Model
# -------------------------------
@st.cache_resource
def load_model():
    return  pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")


summarizer = load_model()

# -------------------------------
# Fetch News from BBC RSS
# -------------------------------
def fetch_bbc_news():
    rss_url = "http://feeds.bbci.co.uk/news/rss.xml"
    feed = feedparser.parse(rss_url)
    articles = []

    for entry in feed.entries:
        title = entry.title
        link = entry.link
        description = entry.get("description", "")

        # Summarize description if not empty
        summary = description
        if description:
            try:
                summary = summarizer(description, max_length=40, min_length=15, do_sample=False)[0]['summary_text']
            except Exception:
                summary = description  # fallback if summarizer fails

        articles.append({
            "title": title,
            "summary": summary,
            "link": link
        })

    return articles

articles = fetch_bbc_news()

# -------------------------------
# Filter by Keyword
# -------------------------------
if keyword:
    articles = [a for a in articles if keyword.lower() in a["title"].lower() or keyword.lower() in a["summary"].lower()]

# -------------------------------
# Display Articles
# -------------------------------
for article in articles[:article_limit]:
    st.markdown(
        f"""
        <div class="card">
            <div class="title">{article['title']}</div>
            <div class="summary">{article['summary']}</div>
            <a href="{article['link']}" target="_blank">🔗 Read Full Article</a>
        </div>
        """,
        unsafe_allow_html=True
    )

# -------------------------------
# Download as CSV
# -------------------------------
if articles:
    df = pd.DataFrame(articles)
    st.download_button(
        label="📥 Download Summarized News as CSV",
        data=df.to_csv(index=False),
        file_name="news_summary.csv",
        mime="text/csv"
    )
else:
    st.info("No news found. Try adjusting your filters.")
