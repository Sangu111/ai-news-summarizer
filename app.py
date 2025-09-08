import streamlit as st
import pandas as pd
from scraper import scrape_bbc
from ai_model import process_news

# Must be the first Streamlit command
st.set_page_config(page_title="AI News Summarizer", layout="wide")

st.title("📰 AI News Summarizer")
st.write("Fetching the latest news articles...")

# Fetch news
news = scrape_bbc()
if not news:
    st.warning("⚠️ No articles found. Please try again later.")
    st.stop()

news = news[:10]  # limit for performance
summarized_news = []

with st.spinner("🔄 Summarizing articles..."):
    for article in news:
        try:
            summary = process_news(article['content'])
        except Exception as e:
            summary = f"⚠️ Error summarizing article: {e}"

        summarized_news.append({
            "Title": article['title'],
            "Link": article['link'],
            "Summary": summary
        })

df = pd.DataFrame(summarized_news)

# Search bar
search_query = st.text_input("🔍 Search news by keyword")
if search_query:
    df = df[df['Title'].str.contains(search_query, case=False, na=False)]

# Display news
for _, row in df.iterrows():
    st.subheader(row['Title'])
    st.write(row['Link'])
    st.write("**Summary:**")
    st.write(row['Summary'])
    st.markdown("---")

# CSV download button
csv = df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="📥 Download Summarized News as CSV",
    data=csv,
    file_name="summarized_news.csv",
    mime="text/csv",
)
