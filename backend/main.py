"""
FastAPI backend for Real-Time News Sentiment and Bias Detection.
"""

import os
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, HttpUrl, field_validator

from bias import detect_bias, detect_emotional_tone
from preprocessing import preprocess_text
from scraper import ScraperError, extract_article
from sentiment import analyze_sentiment

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="News AI — Sentiment & Bias API",
    description=(
        "Analyze news articles for sentiment, media bias, and sensational tone. "
        "Scrapes URLs, runs DistilBERT sentiment, and hybrid bias detection."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

def _normalize_cors_origins(raw: str) -> list[str]:
    """Support Render host-only env values (add https://)."""
    origins: list[str] = []
    for item in raw.split(","):
        o = item.strip()
        if not o:
            continue
        if not o.startswith(("http://", "https://")):
            o = f"https://{o}"
        origins.append(o.rstrip("/"))
    return origins or [
        "http://localhost:8501",
        "http://127.0.0.1:8501",
    ]


# CORS — allow Streamlit frontend (local + Render)
_allowed_origins = _normalize_cors_origins(
    os.getenv(
        "CORS_ORIGINS",
        "http://localhost:8501,http://127.0.0.1:8501",
    )
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Request / Response models ---


class AnalyzeRequest(BaseModel):
    url: HttpUrl = Field(..., description="News article URL to analyze")

    model_config = {"json_schema_extra": {"example": {"url": "https://www.bbc.com/news"}}}


class CompareRequest(BaseModel):
    urls: list[HttpUrl] = Field(
        ...,
        min_length=2,
        max_length=5,
        description="2–5 article URLs to compare",
    )

    @field_validator("urls")
    @classmethod
    def unique_urls(cls, v: list) -> list:
        str_urls = [str(u) for u in v]
        if len(str_urls) != len(set(str_urls)):
            raise ValueError("Duplicate URLs are not allowed.")
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "urls": [
                    "https://www.reuters.com/world/",
                    "https://www.bbc.com/news",
                ]
            }
        }
    }


def _analyze_article_url(url: str) -> dict[str, Any]:
    """Full pipeline: scrape → sentiment → bias → tone."""
    article = extract_article(url)
    text = article["text"]
    summary = article["summary"]

    # Run NLP on article body; fall back to summary if body is short
    analysis_text = text if len(text) > 100 else f"{text} {summary}"

    sentiment = analyze_sentiment(analysis_text)
    bias = detect_bias(analysis_text)
    tone = detect_emotional_tone(analysis_text)

    return {
        "url": article["url"],
        "title": article["title"],
        "summary": article["summary"],
        "publish_date": article["publish_date"],
        "text_length": len(text),
        "preprocessed_preview": preprocess_text(analysis_text)[:300],
        "sentiment": sentiment,
        "bias": {
            "level": bias["level"],
            "score": bias["score"],
            "components": bias.get("components", {}),
        },
        "emotional_tone": tone,
    }


# --- Endpoints ---


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "News AI Backend Running"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/analyze")
def analyze(request: AnalyzeRequest) -> dict[str, Any]:
    """
    Scrape a single news URL and return sentiment + bias analysis.
    """
    url = str(request.url)
    try:
        result = _analyze_article_url(url)
        return {
            "title": result["title"],
            "summary": result["summary"],
            "publish_date": result["publish_date"],
            "url": result["url"],
            "sentiment": result["sentiment"],
            "bias": result["bias"],
            "emotional_tone": result["emotional_tone"],
        }
    except ScraperError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {exc}",
        ) from exc


@app.post("/compare")
def compare(request: CompareRequest) -> dict[str, Any]:
    """
    Analyze multiple articles and return side-by-side comparison metrics.
    """
    articles: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []

    for url in request.urls:
        url_str = str(url)
        try:
            articles.append(_analyze_article_url(url_str))
        except ScraperError as exc:
            errors.append({"url": url_str, "error": str(exc)})
        except Exception as exc:
            errors.append({"url": url_str, "error": str(exc)})

    if not articles:
        raise HTTPException(
            status_code=400,
            detail="No articles could be analyzed.",
        )

    # Aggregate comparison statistics
    sentiment_scores = []
    bias_scores = []
    labels = []

    for a in articles:
        labels.append(a["title"][:50])
        s = a["sentiment"]
        # Map sentiment to numeric for charts: POSITIVE=1, NEGATIVE=-1, NEUTRAL=0
        if s["label"] == "POSITIVE":
            sentiment_scores.append(s["score"])
        elif s["label"] == "NEGATIVE":
            sentiment_scores.append(-s["score"])
        else:
            sentiment_scores.append(0.0)
        bias_scores.append(a["bias"]["score"])

    return {
        "articles": [
            {
                "url": a["url"],
                "title": a["title"],
                "summary": a["summary"],
                "publish_date": a["publish_date"],
                "sentiment": a["sentiment"],
                "bias": a["bias"],
                "emotional_tone": a["emotional_tone"],
            }
            for a in articles
        ],
        "comparison": {
            "titles": labels,
            "sentiment_scores": sentiment_scores,
            "bias_scores": bias_scores,
            "avg_sentiment_score": round(
                sum(sentiment_scores) / len(sentiment_scores), 4
            ),
            "avg_bias_score": round(sum(bias_scores) / len(bias_scores), 4),
        },
        "errors": errors,
        "analyzed_count": len(articles),
        "failed_count": len(errors),
    }
