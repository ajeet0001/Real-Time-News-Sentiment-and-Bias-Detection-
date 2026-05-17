"""
Generate interactive capstone PowerPoint (.pptx).
Run: pip install python-pptx && python generate_pptx.py
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUTPUT = Path(__file__).parent / "News_AI_Capstone_Presentation.pptx"

# Theme colors
NAVY = RGBColor(0x1E, 0x3A, 0x5F)
TEAL = RGBColor(0x0D, 0x94, 0x88)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x33, 0x33, 0x33)
LIGHT_BG = RGBColor(0xF0, 0xF4, 0xF8)


def set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_title_slide(prs: Presentation, title: str, subtitle: str) -> None:
    layout = prs.slide_layouts[6]  # blank
    slide = prs.slides.add_slide(layout)
    set_slide_bg(slide, NAVY)
    box = slide.shapes.add_textbox(Inches(0.6), Inches(2.2), Inches(8.8), Inches(2))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.size = Pt(20)
    p2.font.color.rgb = TEAL
    p2.alignment = PP_ALIGN.CENTER
    p3 = tf.add_paragraph()
    p3.text = "M.Tech Capstone | FastAPI + DistilBERT + Streamlit"
    p3.font.size = Pt(14)
    p3.font.color.rgb = WHITE
    p3.alignment = PP_ALIGN.CENTER


def add_section_slide(prs: Presentation, section: str) -> None:
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    set_slide_bg(slide, TEAL)
    box = slide.shapes.add_textbox(Inches(0.5), Inches(3), Inches(9), Inches(1.2))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.text = section
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER


def add_content_slide(
    prs: Presentation,
    title: str,
    bullets: list[str],
    notes: str = "",
) -> None:
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    set_slide_bg(slide, LIGHT_BG)

    # Title bar
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(1.1))  # rectangle
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tbox = slide.shapes.add_textbox(Inches(0.5), Inches(0.25), Inches(9), Inches(0.7))
    tp = tbox.text_frame.paragraphs[0]
    tp.text = title
    tp.font.size = Pt(28)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    body = slide.shapes.add_textbox(Inches(0.6), Inches(1.4), Inches(8.8), Inches(5.5))
    tf = body.text_frame
    tf.word_wrap = True
    for i, bullet in enumerate(bullets):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.text = bullet
        para.level = 0
        para.font.size = Pt(18)
        para.font.color.rgb = DARK
        para.space_after = Pt(10)

    if notes:
        slide.notes_slide.notes_text_frame.text = notes


def add_two_column_slide(
    prs: Presentation,
    title: str,
    left_title: str,
    left_items: list[str],
    right_title: str,
    right_items: list[str],
) -> None:
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    set_slide_bg(slide, LIGHT_BG)
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(1.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    tbox = slide.shapes.add_textbox(Inches(0.5), Inches(0.25), Inches(9), Inches(0.7))
    tbox.text_frame.paragraphs[0].text = title
    tbox.text_frame.paragraphs[0].font.size = Pt(28)
    tbox.text_frame.paragraphs[0].font.bold = True
    tbox.text_frame.paragraphs[0].font.color.rgb = WHITE

    for col, (ct, items, x) in enumerate(
        [(left_title, left_items, 0.5), (right_title, right_items, 5.2)]
    ):
        h = slide.shapes.add_textbox(Inches(x), Inches(1.35), Inches(4.3), Inches(0.5))
        h.text_frame.paragraphs[0].text = ct
        h.text_frame.paragraphs[0].font.bold = True
        h.text_frame.paragraphs[0].font.size = Pt(16)
        h.text_frame.paragraphs[0].font.color.rgb = TEAL
        b = slide.shapes.add_textbox(Inches(x), Inches(1.9), Inches(4.3), Inches(4.8))
        tf = b.text_frame
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = f"• {item}"
            p.font.size = Pt(15)
            p.font.color.rgb = DARK


def add_demo_slide(prs: Presentation) -> None:
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    set_slide_bg(slide, LIGHT_BG)
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(1.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    tbox = slide.shapes.add_textbox(Inches(0.5), Inches(0.25), Inches(9), Inches(0.7))
    tbox.text_frame.paragraphs[0].text = "Live Demo — Click Links in Slide Show Mode"
    tbox.text_frame.paragraphs[0].font.size = Pt(26)
    tbox.text_frame.paragraphs[0].font.bold = True
    tbox.text_frame.paragraphs[0].font.color.rgb = WHITE

    links = [
        ("Streamlit Dashboard", "http://localhost:8501"),
        ("FastAPI Swagger Docs", "http://127.0.0.1:8000/docs"),
        ("Health Check", "http://127.0.0.1:8000/health"),
        ("GitHub / Project README", "file:///news_ai_system/README.md"),
    ]
    y = 1.6
    for label, url in links:
        box = slide.shapes.add_textbox(Inches(1), Inches(y), Inches(8), Inches(0.6))
        tf = box.text_frame
        p = tf.paragraphs[0]
        p.text = f"► {label}"
        p.font.size = Pt(20)
        p.font.color.rgb = TEAL
        # Hyperlink
        run = p.runs[0] if p.runs else p.add_run()
        run.hyperlink.address = url
        y += 0.75

    hint = slide.shapes.add_textbox(Inches(0.8), Inches(5.2), Inches(8.5), Inches(1))
    hint.text_frame.paragraphs[0].text = (
        "Tip: Start backend (uvicorn) then frontend (streamlit) before presenting."
    )
    hint.text_frame.paragraphs[0].font.size = Pt(14)
    hint.text_frame.paragraphs[0].font.color.rgb = DARK


def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    add_title_slide(
        prs,
        "Real-Time News Sentiment\n& Bias Detection Dashboard",
        "[Student Name] | [Roll Number] | [Institution]",
    )

    add_content_slide(
        prs,
        "Agenda",
        [
            "Problem & motivation",
            "Objectives & scope",
            "System architecture",
            "Technology stack",
            "Core modules (Scrape → NLP → Visualize)",
            "API & dashboard demo",
            "Results & challenges",
            "Conclusion & future work",
        ],
        notes="~15–20 minute presentation. Allow 5 min for Q&A.",
    )

    add_section_slide(prs, "1 — Introduction")

    add_content_slide(
        prs,
        "Problem Statement",
        [
            "Digital news varies widely in sentiment and editorial framing.",
            "Manual bias assessment does not scale across many articles/sources.",
            "Readers need tools to compare tone and sensational language quickly.",
            "Gap: integrated scrape + transformer sentiment + bias signals in one app.",
        ],
    )

    add_content_slide(
        prs,
        "Objectives",
        [
            "Accept single or multiple news article URLs",
            "Scrape title, body, summary, and publish date automatically",
            "Classify sentiment using DistilBERT (CPU-friendly)",
            "Detect bias & sensational tone via hybrid lexicon scoring",
            "Provide FastAPI backend + Streamlit dashboard",
            "Deploy on Render free tier",
        ],
    )

    add_section_slide(prs, "2 — System Design")

    add_content_slide(
        prs,
        "Architecture",
        [
            "User → Streamlit Frontend (charts, metrics, URL input)",
            "HTTP JSON → FastAPI Backend",
            "Pipeline: Scraper → Preprocess → Sentiment → Bias/Tone",
            "Response → Dashboard visualization",
            "Modular Python packages: scraper, sentiment, bias, preprocessing",
        ],
        notes="Draw on whiteboard: three-tier flow if asked.",
    )

    add_two_column_slide(
        prs,
        "Technology Stack",
        "Backend",
        [
            "FastAPI + Uvicorn",
            "newspaper3k + lxml",
            "HuggingFace Transformers",
            "DistilBERT SST-2",
            "PyTorch CPU",
        ],
        "Frontend & Deploy",
        [
            "Streamlit",
            "Matplotlib + Pandas",
            "Render Blueprint",
            "Python 3.11.9",
            "Lazy model loading",
        ],
    )

    add_section_slide(prs, "3 — Implementation")

    add_content_slide(
        prs,
        "Module: Scraper",
        [
            "Library: newspaper3k",
            "URL validation + 15s timeout",
            "Extracts: title, text, summary, publish_date",
            "Custom ScraperError → HTTP 400 with clear message",
        ],
    )

    add_content_slide(
        prs,
        "Module: Sentiment (DistilBERT)",
        [
            "Model: distilbert-base-uncased-finetuned-sst-2-english",
            "Lazy load via @lru_cache (one load per server process)",
            "Output: POSITIVE / NEGATIVE + confidence score",
            "Truncation to 512 tokens for memory efficiency",
        ],
    )

    add_content_slide(
        prs,
        "Module: Bias & Tone",
        [
            "Hybrid lexicon scoring (interpretable components):",
            "  • Subjectivity markers (30%)",
            "  • Emotional keywords (25%)",
            "  • Sensational phrases (20%)",
            "  • Tone extremity (15%) + preprocessed keywords (10%)",
            "Levels: Low / Medium / High Bias",
            "Tone: Neutral → Moderately Emotional → Highly Sensational",
        ],
    )

    add_content_slide(
        prs,
        "REST API Endpoints",
        [
            "GET  /         — Service status",
            "GET  /health   — Render health check",
            "GET  /docs     — Swagger UI (interactive!)",
            "POST /analyze  — Single article JSON analysis",
            "POST /compare  — 2–5 URLs + comparison metrics",
        ],
    )

    add_demo_slide(prs)

    add_content_slide(
        prs,
        "Dashboard Features",
        [
            "Tab 1: Single article — metrics, progress bars, summary",
            "Tab 2: Compare 2–5 sources — bar charts + table",
            "Tab 3: About / documentation",
            "Sidebar: backend URL, health ping, sample URLs",
            "Loading spinners + color-coded sentiment/bias labels",
        ],
    )

    add_section_slide(prs, "4 — Results & Discussion")

    add_content_slide(
        prs,
        "Sample Output",
        [
            "Sentiment: NEGATIVE (0.91 confidence)",
            "Bias: Medium Bias (score 0.45)",
            "Components: subjectivity, emotional density, phrases, tone",
            "Compare view: signed sentiment bars + bias bars per source",
            "API returns JSON suitable for integration/extension",
        ],
        notes="Show live demo or screenshot here.",
    )

    add_content_slide(
        prs,
        "Challenges & Solutions",
        [
            "Windows NumPy / NLTK issues → removed NLTK; Python 3.11 venv",
            "lxml.html.clean → added lxml_html_clean package",
            "Cold start on free tier → build-time model cache",
            "Some sites block scrapers → graceful HTTP 400 errors",
        ],
    )

    add_section_slide(prs, "5 — Conclusion")

    add_content_slide(
        prs,
        "Future Enhancements",
        [
            "Fine-tuned bias classifier on labeled datasets",
            "PostgreSQL history + user accounts",
            "RSS feed ingestion",
            "Docker + CI/CD pipeline",
            "Multilingual models",
        ],
    )

    add_title_slide(prs, "Thank You", "Questions & Discussion")
    # Fix thank you slide subtitle color on navy bg
    slide = prs.slides[-1]
    for shape in slide.shapes:
        if shape.has_text_frame:
            for p in shape.text_frame.paragraphs:
                if "Questions" in (p.text or ""):
                    for run in p.runs:
                        run.font.color.rgb = TEAL

    prs.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    path = build()
    print(f"Created: {path}")
    print("Open in PowerPoint → Slide Show (F5) for hyperlinks & presenter notes.")
