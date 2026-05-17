"""
Sentiment analysis using HuggingFace DistilBERT (lazy-loaded, CPU-friendly).
"""

from functools import lru_cache
from typing import Any

from preprocessing import truncate_for_model

MODEL_NAME = "distilbert-base-uncased-finetuned-sst-2-english"


@lru_cache(maxsize=1)
def _get_sentiment_pipeline():
    """
    Load the sentiment pipeline once and cache for the process lifetime.
    Uses CPU and a lightweight DistilBERT model for Render free tier.
    """
    from transformers import pipeline

    return pipeline(
        "sentiment-analysis",
        model=MODEL_NAME,
        tokenizer=MODEL_NAME,
        device=-1,  # CPU
        truncation=True,
        max_length=512,
    )


def analyze_sentiment(text: str) -> dict[str, Any]:
    """
    Run sentiment analysis on article text.

    Returns:
        {"label": "POSITIVE"|"NEGATIVE", "score": float (0-1 confidence)}
    """
    if not text or not text.strip():
        return {"label": "NEUTRAL", "score": 0.0}

    truncated = truncate_for_model(text, max_chars=4000)
    pipe = _get_sentiment_pipeline()

    # Pipeline returns list of dicts with label and score
    results = pipe(truncated[:512] if len(truncated) > 512 else truncated)
    if not results:
        return {"label": "NEUTRAL", "score": 0.0}

    result = results[0]
    label = str(result.get("label", "NEUTRAL")).upper()
    score = float(result.get("score", 0.0))

    # Normalize label naming for API consumers
    if "POS" in label:
        label = "POSITIVE"
    elif "NEG" in label:
        label = "NEGATIVE"
    else:
        label = "NEUTRAL"

    return {"label": label, "score": round(score, 4)}
