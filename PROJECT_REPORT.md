# Project Report  
## Real-Time News Sentiment and Bias Detection Dashboard

**Project Type:** M.Tech Capstone / Portfolio NLP Application  
**Version:** 1.0.0  
**Status:** Functional (local deployment verified)  
**Repository Root:** `news_ai_system/`

---

## 1. Executive Summary

This project is a full-stack AI/NLP application that accepts news article URLs, automatically scrapes content, and performs:

- **Sentiment analysis** using a fine-tuned DistilBERT transformer model  
- **Media bias detection** using a hybrid lexicon-based scoring system  
- **Emotional/sensational tone detection** using keyword and phrase heuristics  
- **Multi-article comparison** with charts and aggregate metrics  

The system consists of a **FastAPI** REST backend and a **Streamlit** interactive dashboard, designed for deployment on **Render** free tier with CPU-only inference and lazy model loading.

---

## 2. Objectives & Scope

| Objective | Implementation |
|-----------|----------------|
| Accept single/multiple news URLs | `POST /analyze`, `POST /compare` + Streamlit UI |
| Scrape title, text, summary, date | `scraper.py` (newspaper3k) |
| Transformer sentiment | `sentiment.py` (DistilBERT SST-2) |
| Bias detection | `bias.py` (hybrid lexicon scoring) |
| Sensational tone | `detect_emotional_tone()` in `bias.py` |
| API documentation | Swagger UI at `/docs` |
| Deployment-ready | `render.yaml`, `runtime.txt`, split requirements |
| Error handling & loading UX | HTTP exceptions + Streamlit spinners |

---

## 3. Complete File Structure

```
news_ai_system/
│
├── backend/                          # FastAPI REST API
│   ├── main.py                       # App entry, routes, CORS, request models
│   ├── scraper.py                    # URL validation + newspaper3k extraction
│   ├── sentiment.py                  # HuggingFace DistilBERT pipeline (lazy)
│   ├── bias.py                       # Bias + emotional tone (lexicon hybrid)
│   ├── preprocessing.py              # Text cleaning + stopword removal
│   ├── requirements.txt              # Backend Python dependencies
│   ├── reset_venv.ps1                # Windows clean venv reinstall script
│   ├── create_venv.ps1               # Create Python 3.11 venv (Windows)
│   └── setup_windows.ps1             # Points to reset_venv.ps1
│
├── frontend/                         # Streamlit dashboard
│   ├── app.py                        # UI, API client, matplotlib charts
│   └── requirements.txt              # Streamlit, requests, pandas, matplotlib
│
├── tests/
│   └── test_api_examples.py          # API smoke/integration tests
│
├── docs/
│   └── screenshots/                  # Placeholder for portfolio screenshots
│       └── .gitkeep
│
├── render.yaml                       # Render Blueprint (2 web services)
├── runtime.txt                       # Python 3.11.9 (Render)
├── README.md                         # Setup & usage guide
├── PROJECT_REPORT.md                 # This document
└── .gitignore
```

---

## 4. System Architecture

### 4.1 High-Level Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         USER (Web Browser)                              │
└─────────────────────────────────┬───────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STREAMLIT FRONTEND (frontend/app.py)                                   │
│  • URL input / multi-URL compare                                        │
│  • Loading spinners, error messages, metrics cards                      │
│  • Matplotlib comparison charts                                       │
└─────────────────────────────────┬───────────────────────────────────────┘
                                  │ HTTP POST (JSON)
                                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  FASTAPI BACKEND (backend/main.py)                                      │
│  ┌──────────┐  ┌──────────────┐  ┌────────────┐  ┌──────────────────┐ │
│  │ scraper  │→ │ preprocessing│→ │ sentiment  │  │ bias + tone      │ │
│  │ newspaper│  │ stopwords    │  │ DistilBERT │  │ lexicon hybrid   │ │
│  └──────────┘  └──────────────┘  └────────────┘  └──────────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.2 Technology Stack

| Layer | Technologies |
|-------|----------------|
| API Framework | FastAPI, Uvicorn, Pydantic v2 |
| Frontend | Streamlit, Requests, Pandas, Matplotlib |
| NLP — Sentiment | HuggingFace Transformers, DistilBERT SST-2 |
| NLP — Bias/Tone | Custom lexicons (no NLTK/TextBlob dependency) |
| Scraping | newspaper3k, BeautifulSoup4, lxml, lxml_html_clean |
| ML Runtime | PyTorch (CPU), NumPy |
| Deployment | Render (Blueprint), Python 3.11.9 |

---

## 5. Detailed Module Working

### 5.1 `backend/scraper.py` — Article Extraction

**Purpose:** Download and parse news pages into structured fields.

**Flow:**
1. `validate_url(url)` — checks scheme (`http/https`), domain, regex pattern  
2. Creates `newspaper.Article` with 15s timeout and browser user-agent  
3. `article.download()` → `article.parse()`  
4. Returns `{title, text, summary, publish_date, url}`  

**Error handling:**
- `ScraperError` for invalid URLs, timeouts, network failures, empty content  
- Summary fallback: first 3 sentences if newspaper does not generate summary  

---

### 5.2 `backend/preprocessing.py` — Text Cleaning

**Purpose:** Normalize text before bias keyword analysis.

**Steps:**
1. Lowercase  
2. Remove punctuation  
3. Remove ~170 built-in English stopwords (no NLTK download required)  
4. Collapse whitespace  

**Functions:**
- `preprocess_text(text)` → cleaned string  
- `truncate_for_model(text, max_chars=4000)` → limits input for DistilBERT memory  

---

### 5.3 `backend/sentiment.py` — Transformer Sentiment

**Model:** `distilbert-base-uncased-finetuned-sst-2-english`  

**Design choices:**
- `@lru_cache` on `_get_sentiment_pipeline()` — model loads **once per process**  
- `device=-1` — CPU only (Render free tier compatible)  
- Input truncated to 512 tokens / 4000 characters  

**Output:**
```json
{
  "label": "POSITIVE" | "NEGATIVE" | "NEUTRAL",
  "score": 0.0 to 1.0
}
```

`score` = model confidence for the predicted label.

---

### 5.4 `backend/bias.py` — Hybrid Bias & Tone Detection

**Purpose:** Estimate editorial bias and sensationalism without heavy dependencies.

#### Signals Used

| Signal | Method | Weight in bias score |
|--------|--------|----------------------|
| Subjectivity | Count of opinion markers (I, we, believe, clearly, should…) | 30% |
| Emotional keywords | Density of words like "shocking", "outrage", "scandal" | 25% |
| Sensational phrases | Regex patterns ("breaking news", "you won't believe") | 20% |
| Tone extremity | Positive vs negative lexicon imbalance | 15% |
| Keyword bias (preprocessed) | Emotional density on stopword-stripped text | 10% |

#### Bias Levels

| Score Range | Level |
|-------------|-------|
| 0.00 – 0.34 | Low Bias |
| 0.35 – 0.64 | Medium Bias |
| 0.65 – 1.00 | High Bias |

#### Emotional Tone (`detect_emotional_tone`)

Combines emotional density, sensational phrases, and tone extremity into:
- **Neutral** / **Moderately Emotional** / **Highly Sensational**

---

### 5.5 `backend/main.py` — API Orchestration

**Core pipeline** (`_analyze_article_url`):

```
URL → extract_article() → analysis_text
     → analyze_sentiment()
     → detect_bias()
     → detect_emotional_tone()
     → JSON response
```

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health message |
| GET | `/health` | `{ "status": "healthy" }` for Render |
| GET | `/docs` | Swagger UI |
| POST | `/analyze` | Single article analysis |
| POST | `/compare` | 2–5 articles + comparison stats |

**Security & validation:**
- CORS middleware (`CORS_ORIGINS` env var)  
- Pydantic `HttpUrl` validation  
- Duplicate URL check on `/compare`  
- `ScraperError` → HTTP 400; other errors → HTTP 500  

---

### 5.6 `frontend/app.py` — Streamlit Dashboard

**Tabs:**
1. **Single Article** — one URL, metrics + progress bars  
2. **Compare Articles** — 2–5 URLs, horizontal bar charts, summary table  
3. **About** — project overview  

**Features:**
- Configurable backend URL (sidebar) — supports Render host auto-prefix `https://`  
- `st.spinner` during API calls  
- Color-coded sentiment/bias metrics (🟢🟡🔴)  
- Matplotlib `barh` charts for sentiment (signed) and bias scores  
- Pandas dataframe for comparison table  

**Environment variables:**
- `BACKEND_URL` — API base (default `http://127.0.0.1:8000`)  
- `API_TIMEOUT` — seconds (default 120, Render 180)  

---

## 6. End-to-End Data Flow

### Single Article Analysis

```
User enters URL in Streamlit
        │
        ▼
POST /analyze  {"url": "https://..."}
        │
        ▼
scraper.extract_article()
   → title, text, summary, publish_date
        │
        ▼
sentiment.analyze_sentiment(text)
   → {label, score}
        │
        ▼
bias.detect_bias(text)
   → {level, score, components}
        │
        ▼
bias.detect_emotional_tone(text)
   → {tone, emotional_density, ...}
        │
        ▼
JSON response → Streamlit renders metrics + summary
```

### Multi-Article Comparison

```
User enters 2–5 URLs (one per line)
        │
        ▼
POST /compare  {"urls": [...]}
        │
        ▼
For each URL: run full pipeline (errors collected per URL)
        │
        ▼
Aggregate: avg_sentiment_score, avg_bias_score
        │
        ▼
Streamlit: bar charts + table + expandable per-article details
```

---

## 7. API Reference

### `POST /analyze`

**Request:**
```json
{
  "url": "https://www.bbc.com/news/world"
}
```

**Response:**
```json
{
  "title": "Article Title",
  "summary": "Article summary...",
  "publish_date": "2024-06-01T12:00:00",
  "url": "https://...",
  "sentiment": {
    "label": "NEGATIVE",
    "score": 0.9123
  },
  "bias": {
    "level": "Medium Bias",
    "score": 0.4521,
    "components": {
      "subjectivity": 0.35,
      "emotional_keyword_density": 0.12,
      "sensational_phrases": 0.0,
      "tone_extremity": 0.28
    }
  },
  "emotional_tone": {
    "tone": "Moderately Emotional",
    "emotional_density": 0.08,
    "sensational_phrase_score": 0.0,
    "tone_extremity": 0.28,
    "combined_score": 0.21
  }
}
```

### `POST /compare`

**Request:**
```json
{
  "urls": [
    "https://www.bbc.com/news/world",
    "https://www.reuters.com/world/"
  ]
}
```

**Response (abbreviated):**
```json
{
  "articles": [ /* same shape as analyze per article */ ],
  "comparison": {
    "titles": ["...", "..."],
    "sentiment_scores": [0.85, -0.72],
    "bias_scores": [0.45, 0.38],
    "avg_sentiment_score": 0.065,
    "avg_bias_score": 0.415
  },
  "errors": [],
  "analyzed_count": 2,
  "failed_count": 0
}
```

**Sentiment score encoding for charts:**  
- POSITIVE → `+confidence`  
- NEGATIVE → `-confidence`  
- NEUTRAL → `0`  

---

## 8. Performance & Deployment Optimizations

| Optimization | Details |
|--------------|---------|
| Lightweight model | DistilBERT (~66M params), not BERT-large |
| Lazy loading | `@lru_cache` — pipeline loads on first analyze request |
| CPU inference | `device=-1`, no GPU required |
| Text truncation | 4000 chars / 512 tokens max for transformer |
| Build-time model cache | Render `buildCommand` pre-downloads DistilBERT |
| No NLTK/TextBlob | Avoids Windows install issues; faster cold start |
| Split services | Backend + frontend as separate Render web services |
| Health check | `/health` for Render monitoring |

---

## 9. Local Setup (Verified Workflow)

```powershell
cd news_ai_system\backend
.\reset_venv.ps1          # or: py -3.11 -m venv venv && pip install -r requirements.txt
.\venv\Scripts\activate
pip install lxml_html_clean   # if newspaper import fails
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

```powershell
cd news_ai_system\frontend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
$env:BACKEND_URL="http://127.0.0.1:8000"
streamlit run app.py
```

**URLs:**
- API: http://127.0.0.1:8000  
- Swagger: http://127.0.0.1:8000/docs  
- Dashboard: http://localhost:8501  

---

## 10. Render Deployment

`render.yaml` defines two **free-tier web services:**

| Service | Start Command | Port |
|---------|---------------|------|
| `news-ai-backend` | `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT` | `$PORT` |
| `news-ai-frontend` | `cd frontend && streamlit run app.py ...` | `$PORT` |

**Environment:**
- Backend: `CORS_ORIGINS`, `HF_HOME`, `TRANSFORMERS_CACHE`  
- Frontend: `BACKEND_URL` (from backend service host), `API_TIMEOUT=180`  

---

## 11. Testing

**File:** `tests/test_api_examples.py`

| Test | Description |
|------|-------------|
| `test_root` | GET `/` returns running message |
| `test_health` | GET `/health` returns healthy |
| `test_analyze_invalid_url` | Invalid URL → 422 |
| `test_analyze_sample` | Live scrape + NLP (marked slow) |
| `test_compare_sample` | Multi-URL comparison (marked slow) |

```bash
pytest tests/test_api_examples.py -v -m "not slow"
```

---

## 12. Known Limitations

1. **Scraping** — Some sites block bots; may return HTTP 400.  
2. **Cold start** — First DistilBERT request after idle can take 30–90 seconds on free tier.  
3. **Bias model** — Lexicon/heuristic based, not a trained bias classifier; suitable for demonstration, not legal/media certification.  
4. **Single-segment sentiment** — Full article truncated; very long articles analyzed on partial text.  
5. **English only** — Model and lexicons optimized for English news.  

---

## 13. Future Enhancements

- PostgreSQL storage for analysis history  
- RSS feed ingestion  
- Fine-tuned bias classification model (e.g., MBFC-labeled data)  
- PDF/HTML export of reports  
- Authentication and rate limiting  
- Docker Compose for one-command local deploy  

---

## 14. Conclusion

The **Real-Time News Sentiment and Bias Detection Dashboard** successfully integrates web scraping, transformer-based sentiment analysis, and rule-based bias/tone detection into a modular, deployable full-stack application. The architecture separates concerns (scrape → preprocess → analyze → visualize), supports portfolio demonstration and academic evaluation, and runs on consumer hardware and cloud free tiers without GPU dependencies.

---

**Document generated for capstone submission.**  
**Project path:** `C:\Users\asus\.cursor\projects\empty-window\news_ai_system`
