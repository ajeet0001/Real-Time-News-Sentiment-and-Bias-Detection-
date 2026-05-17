# Deploy on Render — Step-by-Step Guide

Deploy **two free web services**: FastAPI backend + Streamlit frontend.

---

## Prerequisites

1. [Render account](https://dashboard.render.com/register) (free)
2. [GitHub account](https://github.com)
3. Project pushed to a **GitHub repository** (repo root = `news_ai_system` folder contents)

---

## Step 1 — Push code to GitHub

From your project folder:

```powershell
cd C:\Users\asus\.cursor\projects\empty-window\news_ai_system

git init
git add .
git commit -m "News AI: sentiment and bias dashboard for Render"
```

Create a new repo on GitHub (e.g. `news-sentiment-dashboard`), then:

```powershell
git remote add origin https://github.com/YOUR_USERNAME/news-sentiment-dashboard.git
git branch -M main
git push -u origin main
```

> **Important:** The repository root must contain `render.yaml`, `backend/`, and `frontend/` at the top level (not inside another folder).

---

## Step 2 — Deploy with Blueprint (recommended)

1. Open [Render Dashboard](https://dashboard.render.com/)
2. Click **New +** → **Blueprint**
3. Connect your GitHub account if needed
4. Select repository `news-sentiment-dashboard`
5. Render detects `render.yaml` → click **Apply**

Render creates:

| Service | Name | URL |
|---------|------|-----|
| Backend | `news-ai-backend` | `https://news-ai-backend.onrender.com` |
| Frontend | `news-ai-frontend` | `https://news-ai-frontend.onrender.com` |

6. Wait for both builds (backend **15–25 min** first time — PyTorch + DistilBERT)

---

## Step 3 — Verify deployment

### Backend

Open:

- https://news-ai-backend.onrender.com/  
  → `{"message":"News AI Backend Running"}`
- https://news-ai-backend.onrender.com/health  
  → `{"status":"healthy"}`
- https://news-ai-backend.onrender.com/docs  
  → Swagger UI

### Frontend

Open:

- https://news-ai-frontend.onrender.com  

In the sidebar, **Backend API URL** should already point to your backend (set via `BACKEND_URL`).

Click **Ping Backend** → should show success.

### Test analysis

1. Paste a URL, e.g. `https://www.bbc.com/news/world`
2. Click **Analyze**
3. First request after idle may take **60–120 seconds** (cold start + model load)

---

## Step 4 — Environment variables (auto-configured)

Blueprint wires these automatically:

| Service | Variable | Source |
|---------|----------|--------|
| Frontend | `BACKEND_URL` | Backend hostname |
| Backend | `CORS_ORIGINS` | Frontend hostname |
| Both | `PYTHON_VERSION` | `3.11.9` |

Manual override (Render → service → **Environment**):

| Variable | Example |
|----------|---------|
| `CORS_ORIGINS` | `https://news-ai-frontend.onrender.com` |
| `BACKEND_URL` | `https://news-ai-backend.onrender.com` |

---

## Manual deploy (without Blueprint)

### Backend web service

| Setting | Value |
|---------|--------|
| **Build Command** | `bash backend/render_build.sh` |
| **Start Command** | `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT` |
| **Health Check Path** | `/health` |

### Frontend web service

| Setting | Value |
|---------|--------|
| **Build Command** | `pip install -r frontend/requirements.txt` |
| **Start Command** | `cd frontend && streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true` |
| **Env** `BACKEND_URL` | `https://news-ai-backend.onrender.com` |

Then set backend `CORS_ORIGINS` = your frontend URL.

---

## Troubleshooting

### Build fails (out of memory / timeout)

- Free tier build limit is tight for PyTorch. **Retry deploy** once.
- If it keeps failing, remove model pre-cache from `backend/render_build.sh` (last `python -c` block) — model downloads on first request instead.

### Backend crashes at runtime (OOM)

- Free plan has **512 MB RAM**. DistilBERT may exceed this.
- Options: upgrade to **Starter** ($7/mo) OR use a smaller model (contact maintainer).

### Frontend cannot reach backend

- Check `BACKEND_URL` in frontend env (must be `https://news-ai-backend.onrender.com`)
- Check backend logs for CORS errors
- Set `CORS_ORIGINS` manually to full frontend URL with `https://`

### Cold start (slow first request)

- Free services **spin down after ~15 min** inactivity
- First click wakes server — wait 30–90 seconds
- Subsequent requests are faster until next sleep

### Scraper fails on some URLs

- Normal — sites block cloud IPs. Try BBC/Reuters URLs.

---

## URLs after deploy (save these)

```
Backend API:  https://news-ai-backend.onrender.com
API Docs:     https://news-ai-backend.onrender.com/docs
Dashboard:    https://news-ai-frontend.onrender.com
```

---

## Redeploy after code changes

```powershell
git add .
git commit -m "Update deployment"
git push
```

Render auto-deploys on push to `main` (if enabled in service settings).

---

## Free tier limits (summary)

| Limit | Value |
|-------|--------|
| RAM | 512 MB per service |
| Build time | ~15–25 min for backend first build |
| Sleep | After 15 min idle |
| Custom domains | Supported |

Good luck with your capstone demo.
