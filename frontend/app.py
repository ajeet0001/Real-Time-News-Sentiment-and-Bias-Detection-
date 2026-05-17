"""
Streamlit dashboard for News Sentiment & Bias Detection.
Connects to the FastAPI backend (local or Render).
"""

import os

import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st

# --- Configuration ---

def _normalize_backend_url(url: str) -> str:
    """Ensure Render-style host-only env vars become full HTTPS URLs."""
    url = (url or "").strip().rstrip("/")
    if not url:
        return "http://127.0.0.1:8000"
    if not url.startswith(("http://", "https://")):
        return f"https://{url}"
    return url


DEFAULT_BACKEND = _normalize_backend_url(
    os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
)
REQUEST_TIMEOUT = int(os.getenv("API_TIMEOUT", "120"))

st.set_page_config(
    page_title="News Sentiment & Bias Dashboard",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom styling for portfolio polish
st.markdown(
    """
    <style>
    .main-header { font-size: 2rem; font-weight: 700; color: #1e3a5f; }
    .metric-positive { color: #0d9488; font-weight: 600; }
    .metric-negative { color: #dc2626; font-weight: 600; }
    .metric-neutral { color: #64748b; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_backend_url() -> str:
    raw = st.session_state.get("backend_url", DEFAULT_BACKEND)
    return _normalize_backend_url(raw)


def api_post(path: str, payload: dict) -> dict:
    """POST to backend with error handling."""
    url = f"{get_backend_url()}{path}"
    response = requests.post(url, json=payload, timeout=REQUEST_TIMEOUT)
    if response.status_code >= 400:
        detail = response.json().get("detail", response.text)
        if isinstance(detail, list):
            detail = "; ".join(str(d) for d in detail)
        raise RuntimeError(str(detail))
    return response.json()


def sentiment_color(label: str) -> str:
    label = (label or "").upper()
    if "POS" in label:
        return "🟢"
    if "NEG" in label:
        return "🔴"
    return "🟡"


def bias_color(level: str) -> str:
    level = (level or "").lower()
    if "low" in level:
        return "🟢"
    if "high" in level:
        return "🔴"
    return "🟠"


def render_sentiment_metrics(sentiment: dict) -> None:
    label = sentiment.get("label", "NEUTRAL")
    score = float(sentiment.get("score", 0))
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Sentiment", f"{sentiment_color(label)} {label}")
    with col2:
        st.metric("Confidence", f"{score:.1%}")
    st.progress(min(max(score, 0.0), 1.0))


def render_bias_metrics(bias: dict) -> None:
    level = bias.get("level", "Unknown")
    score = float(bias.get("score", 0))
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Bias Level", f"{bias_color(level)} {level}")
    with col2:
        st.metric("Bias Score", f"{score:.2f}")
    st.progress(min(max(score, 0.0), 1.0))


def plot_comparison(comparison: dict, articles: list) -> None:
    """Matplotlib charts for multi-article comparison."""
    titles = [a["title"][:35] + "…" if len(a["title"]) > 35 else a["title"] for a in articles]
    bias_scores = [a["bias"]["score"] for a in articles]
    sentiment_labels = [a["sentiment"]["label"] for a in articles]
    sentiment_scores = [a["sentiment"]["score"] for a in articles]

    # Signed sentiment for bar chart
    signed = []
    for label, sc in zip(sentiment_labels, sentiment_scores):
        if label == "POSITIVE":
            signed.append(sc)
        elif label == "NEGATIVE":
            signed.append(-sc)
        else:
            signed.append(0.0)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    colors_sent = ["#0d9488" if v >= 0 else "#dc2626" for v in signed]
    axes[0].barh(titles, signed, color=colors_sent)
    axes[0].set_xlabel("Sentiment (signed confidence)")
    axes[0].set_title("Sentiment Comparison")
    axes[0].axvline(0, color="#64748b", linewidth=0.8)
    axes[0].set_xlim(-1.05, 1.05)

    axes[1].barh(titles, bias_scores, color="#f59e0b")
    axes[1].set_xlabel("Bias Score (0–1)")
    axes[1].set_title("Bias Comparison")
    axes[1].set_xlim(0, 1.05)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    # Summary table
    df = pd.DataFrame(
        {
            "Title": titles,
            "Sentiment": sentiment_labels,
            "Confidence": sentiment_scores,
            "Bias Level": [a["bias"]["level"] for a in articles],
            "Bias Score": bias_scores,
        }
    )
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_single_result(data: dict) -> None:
    st.subheader(data.get("title", "Article"))
    if data.get("publish_date"):
        st.caption(f"Published: {data['publish_date']}")
    st.write(data.get("summary", ""))

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Sentiment Analysis")
        render_sentiment_metrics(data.get("sentiment", {}))
    with col2:
        st.markdown("#### Bias Detection")
        render_bias_metrics(data.get("bias", {}))

    tone = data.get("emotional_tone", {})
    if tone:
        st.markdown("#### Emotional / Sensational Tone")
        tcol1, tcol2, tcol3 = st.columns(3)
        tcol1.metric("Tone", tone.get("tone", "—"))
        tcol2.metric("Emotional Density", f"{tone.get('emotional_density', 0):.2f}")
        tcol3.metric("Sensational Score", f"{tone.get('sensational_phrase_score', 0):.2f}")


# --- Sidebar ---

with st.sidebar:
    st.title("⚙️ Settings")
    backend_input = st.text_input(
        "Backend API URL",
        value=DEFAULT_BACKEND,
        help="FastAPI base URL (local or Render web service)",
    )
    if backend_input:
        st.session_state["backend_url"] = backend_input.rstrip("/")

    st.divider()
    st.markdown("### Sample URLs")
    st.code(
        "https://www.bbc.com/news/world\n"
        "https://www.reuters.com/world/",
        language=None,
    )
    st.markdown("### Health Check")
    if st.button("Ping Backend"):
        try:
            r = requests.get(f"{get_backend_url()}/", timeout=10)
            st.success(r.json().get("message", "OK"))
        except Exception as e:
            st.error(str(e))


# --- Main UI ---

st.markdown('<p class="main-header">📰 Real-Time News Sentiment & Bias Dashboard</p>', unsafe_allow_html=True)
st.markdown(
    "Analyze news articles for **sentiment**, **media bias**, and **sensational tone**. "
    "Paste one or more URLs below."
)

tab1, tab2, tab3 = st.tabs(["Single Article", "Compare Articles", "About"])

with tab1:
    url = st.text_input("Article URL", placeholder="https://www.example.com/news/article")
    if st.button("Analyze", type="primary", key="analyze_single"):
        if not url or not url.strip():
            st.warning("Please enter a valid article URL.")
        else:
            with st.spinner("Scraping article and running NLP models (first run may take a minute)…"):
                try:
                    data = api_post("/analyze", {"url": url.strip()})
                    st.success("Analysis complete!")
                    render_single_result(data)
                except requests.exceptions.ConnectionError:
                    st.error(
                        f"Cannot connect to backend at `{get_backend_url()}`. "
                        "Start the API with: `cd backend && uvicorn main:app --reload`"
                    )
                except Exception as e:
                    st.error(f"Analysis failed: {e}")

with tab2:
    st.markdown("Enter **2–5** URLs (one per line) to compare side by side.")
    urls_text = st.text_area(
        "Article URLs",
        height=120,
        placeholder="https://source-a.com/article\nhttps://source-b.com/article",
    )
    if st.button("Compare", type="primary", key="compare_multi"):
        urls = [u.strip() for u in urls_text.strip().splitlines() if u.strip()]
        if len(urls) < 2:
            st.warning("Please provide at least 2 URLs.")
        elif len(urls) > 5:
            st.warning("Maximum 5 URLs per comparison.")
        else:
            with st.spinner("Analyzing multiple articles…"):
                try:
                    data = api_post("/compare", {"urls": urls})
                    articles = data.get("articles", [])
                    if not articles:
                        st.error("No articles were analyzed successfully.")
                    else:
                        st.success(
                            f"Compared {data.get('analyzed_count', len(articles))} article(s)."
                        )
                        comp = data.get("comparison", {})
                        if comp:
                            c1, c2 = st.columns(2)
                            c1.metric("Avg Sentiment (signed)", f"{comp.get('avg_sentiment_score', 0):.3f}")
                            c2.metric("Avg Bias Score", f"{comp.get('avg_bias_score', 0):.3f}")
                        plot_comparison(comp, articles)
                        for err in data.get("errors", []):
                            st.warning(f"Failed: {err.get('url')} — {err.get('error')}")
                        with st.expander("Full article details"):
                            for art in articles:
                                render_single_result(art)
                                st.divider()
                except requests.exceptions.ConnectionError:
                    st.error("Backend unreachable. Check API URL in the sidebar.")
                except Exception as e:
                    st.error(f"Comparison failed: {e}")

with tab3:
    st.markdown(
        """
        ### Project Overview
        This capstone dashboard uses:
        - **FastAPI** backend with `/analyze` and `/compare` endpoints
        - **DistilBERT** (`distilbert-base-uncased-finetuned-sst-2-english`) for sentiment
        - **Hybrid bias detection** (TextBlob + keyword heuristics)
        - **newspaper3k** for article scraping
        - **Streamlit** for interactive visualization

        ### API Docs
        Open `{backend}/docs` for interactive Swagger documentation.

        ### Deployment
        Designed for **Render** free tier with lazy model loading and CPU-only inference.
        """
    )
