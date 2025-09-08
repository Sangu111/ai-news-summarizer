from transformers import pipeline
from functools import lru_cache

@lru_cache(maxsize=1)
def load_summarizer():
    """Load the summarization model once and cache it."""
    return pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")

summarizer = load_summarizer()

def process_news(article_text: str) -> str:
    """Summarize a news article."""
    if not article_text.strip():
        return "⚠️ No content available to summarize."

    max_len = min(120, len(article_text.split()) // 2)
    min_len = max(30, max_len // 3)

    try:
        summary = summarizer(article_text, max_length=max_len, min_length=min_len, do_sample=False)
        return summary[0]['summary_text']
    except Exception as e:
        return f"⚠️ Summarization failed: {str(e)}"
