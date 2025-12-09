from transformers import pipeline
from functools import lru_cache


@lru_cache(maxsize=1)
def load_summarizer():
    """Load the summarization model once and cache it."""
    return pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")


summarizer = load_summarizer()


def process_news(article_text: str) -> str:
    """Summarize a news article with safe length parameters.

    This function computes conservative `max_length` and `min_length` values
    based on the input length and guarantees `min_length < max_length` to
    avoid generation warnings when inputs are short.
    """
    if not article_text or not article_text.strip():
        return "⚠️ No content available to summarize."

    words = article_text.split()
    token_est = max(20, len(words))  # conservative token estimate from words

    # Determine max_length proportional to input length, bounded reasonably
    max_len = min(240, max(40, token_est // 2))

    # min_length should be smaller than max_length and not too large
    min_len = min(80, max(10, max_len // 4))

    # Safety: ensure min_len < max_len
    if min_len >= max_len:
        min_len = max(10, max_len // 6)

    try:
        summary = summarizer(article_text, max_length=int(max_len), min_length=int(min_len), do_sample=False)
        if isinstance(summary, list) and len(summary) > 0:
            return summary[0].get('summary_text', '')
        return str(summary)
    except Exception as e:
        return f"⚠️ Summarization failed: {str(e)}"
