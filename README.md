# Real-Time News Sentiment and Bias Detection Dashboard

Portfolio-quality NLP capstone: scrape news URLs, analyze sentiment with **DistilBERT**, detect media bias and sensational tone, and visualize results in an interactive **Streamlit** dashboard backed by **FastAPI**.

![Dashboard Screenshot](docs/screenshots/dashboard.png)
*Placeholder — add your own screenshot after deployment*

---

## Features

- **URL scraping** — automatic extraction of title, body, summary, and publish date (`newspaper3k`)
- **Sentiment analysis** — `distilbert-base-uncased-finetuned-sst-2-english` (CPU, lazy-loaded)
- **Bias detection** — hybrid scoring: TextBlob subjectivity, emotional keywords, sensational phrases, tone extremity
- **Emotional / sensational tone** — dedicated tone metrics
- **Multi-article comparison** — side-by-side charts (matplotlib)
- **Production API** — FastAPI with OpenAPI docs, CORS, validation, and error handling
- **Render-ready** — optimized for free tier (no GPU, minimal RAM, build-time model cache)

---

## Architecture

```
┌─────────────────┐      HTTP       ┌──────────────────────────────┐
│  Streamlit UI   │ ──────────────► │  FastAPI Backend             │
│  frontend/app.py│                 │  backend/main.py             │
└─────────────────┘                 │    ├── scraper.py            │
                                    │    ├── sentiment.py (BERT) │
                                    │    ├── bias.py (hybrid)    │
                                    │    └── preprocessing.py    │
                                    └──────────────────────────────┘
```

| Layer      | Technology |
|-----------|------------|
| API       | FastAPI, Uvicorn, Pydantic |
| Frontend  | Streamlit, pandas, matplotlib |
| NLP       | HuggingFace Transformers, lexicon-based bias detection |
| Scraping  | newspaper3k, BeautifulSoup4 |

---

## Project Structure

```
news_ai_system/
├── backend/
│   ├── main.py
│   ├── scraper.py
│   ├── sentiment.py
│   ├── bias.py
│   ├── preprocessing.py
│   └── requirements.txt
├── frontend/
│   ├── app.py
│   └── requirements.txt
├── tests/
│   └── test_api_examples.py
├── render.yaml
├── runtime.txt
├── README.md
└── .gitignore
```

---

## Installation (Local)

### Prerequisites

- Python **3.11.9** recommended (see `runtime.txt`) — matches Render deployment
- pip

> **Important (Windows):** If you use **Python 3.13+**, `numpy==1.26.4` is **not available**. Either use Python 3.11 (recommended) or NumPy 2.x (handled automatically by `setup_windows.ps1`).

### 1. Clone and enter project

```bash
cd news_ai_system
```

### 2. Backend setup

**Windows (recommended — Python 3.11):**

```powershell
cd backend
.\create_venv.ps1
.\venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

If packages are broken (`regex`, `pydantic_core`, NLTK errors), run a **clean reinstall**:

```powershell
.\reset_venv.ps1
```

**macOS / Linux:**

```bash
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python setup_nltk.py
```

### 3. Frontend setup (new terminal)

```bash
cd frontend
python -m venv venv
venv\Scripts\activate   # or source venv/bin/activate
pip install -r requirements.txt
```

---

## Local Usage

**Terminal 1 — API**

```bash
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 — Dashboard**

```bash
cd frontend
set BACKEND_URL=http://127.0.0.1:8000   # Windows
# export BACKEND_URL=http://127.0.0.1:8000  # macOS/Linux
streamlit run app.py
```

Open:

- Dashboard: http://localhost:8501
- API docs: http://127.0.0.1:8000/docs

---

## API Usage

### `GET /`

```bash
curl http://127.0.0.1:8000/
```

**Response**

```json
{"message": "News AI Backend Running"}
```

### `POST /analyze`

```bash
curl -X POST http://127.0.0.1:8000/analyze \
  -H "Content-Type: application/json" \
  -d "{\"url\": \"https://www.bbc.com/news/world\"}"
```

**Example response**

```json
{
  "title": "Example Headline",
  "summary": "Article summary text...",
  "publish_date": "2024-01-15T10:00:00",
  "url": "https://www.bbc.com/news/world",
  "sentiment": {
    "label": "NEGATIVE",
    "score": 0.9123
  },
  "bias": {
    "level": "Medium Bias",
    "score": 0.4521,
    "components": {
      "subjectivity": 0.55,
      "emotional_keyword_density": 0.12,
      "sensational_phrases": 0.0,
      "tone_extremity": 0.34
    }
  },
  "emotional_tone": {
    "tone": "Moderately Emotional",
    "emotional_density": 0.08,
    "sensational_phrase_score": 0.0,
    "tone_extremity": 0.34,
    "combined_score": 0.21
  }
}
```

### `POST /compare`

```bash
curl -X POST http://127.0.0.1:8000/compare \
  -H "Content-Type: application/json" \
  -d "{\"urls\": [\"https://www.bbc.com/news/world\", \"https://www.reuters.com/world/\"]}"
```

Returns per-article results plus `comparison` aggregates for charts.

---

## Sample Test URLs

| Source   | URL |
|----------|-----|
| BBC      | https://www.bbc.com/news/world |
| Reuters  | https://www.reuters.com/world/ |

> Some sites block scrapers; failures return HTTP 400 with a clear message.

**Run tests**

```bash
pip install pytest requests
# With backend running:
pytest tests/test_api_examples.py -v -m "not slow"
```

---

## Render Deployment

**Full guide:** see [DEPLOY_RENDER.md](DEPLOY_RENDER.md)

### Option A — Blueprint (`render.yaml`)

1. Push this repo to GitHub.
2. In [Render Dashboard](https://dashboard.render.com/) → **New** → **Blueprint**.
3. Connect the repository; Render creates **news-ai-backend** and **news-ai-frontend**.
4. Set `CORS_ORIGINS` on the backend to your Streamlit URL (e.g. `https://news-ai-frontend.onrender.com`).
5. Wait for the first deploy (model download in build step can take several minutes).

### Option B — Manual web services

**Backend**

- Root directory: repository root
- Build: `pip install -r backend/requirements.txt`
- Start: `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT`

**Frontend**

- Build: `pip install -r frontend/requirements.txt`
- Start: `cd frontend && streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
- Env: `BACKEND_URL=https://your-backend.onrender.com`

### Free-tier tips

- First request after idle may be slow (cold start + model load).
- DistilBERT is used instead of BERT-large to stay within memory limits.
- Models are pre-cached during the backend **build** command in `render.yaml`.

---

## Screenshots

| View | Path |
|------|------|
| Single article | `docs/screenshots/single-analysis.png` |
| Comparison | `docs/screenshots/comparison.png` |
| API docs | `docs/screenshots/swagger.png` |

Add screenshots after running locally or on Render.

---

## Environment Variables

| Variable | Service | Description |
|----------|---------|-------------|
| `BACKEND_URL` | Frontend | FastAPI base URL |
| `CORS_ORIGINS` | Backend | Comma-separated allowed origins |
| `API_TIMEOUT` | Frontend | Request timeout seconds (default 120) |
| `TRANSFORMERS_CACHE` | Backend | HuggingFace cache directory |

---

## Troubleshooting (Windows)

| Symptom | Fix |
|---------|-----|
| `No matching distribution found for numpy==1.26.4` | You are on **Python 3.13+**. Run `.\create_venv.ps1` (uses 3.11) **or** `pip install "numpy>=2.1.0,<2.5.0"` then `.\setup_windows.ps1` |
| `Numpy built with MINGW-W64` warnings | Recreate venv with Python 3.11: `.\create_venv.ps1` |
| `ImportError: regex._regex` or NLTK fails | Run `.\reset_venv.ps1` — NLTK/TextBlob removed; uses built-in lexicons |
| `No module named pydantic_core._pydantic_core` | Run `.\reset_venv.ps1` (corrupted venv) |

---

## License & Academic Use

Suitable for M.Tech / portfolio capstone projects. Extend bias lexicons, add source-specific models, or plug in a database for article history as future work.

---

## Authors

Built as a modular, beginner-friendly reference implementation for real-time news NLP analytics.
