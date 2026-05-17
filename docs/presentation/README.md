# Capstone Presentation

Two formats: **PowerPoint (.pptx)** and **interactive HTML (Reveal.js)**.

## 1. PowerPoint (.pptx)

```powershell
cd docs\presentation
pip install python-pptx
python generate_pptx.py
```

Opens: **`News_AI_Capstone_Presentation.pptx`**

### Interactive features in PowerPoint
- **Slide Show (F5)** — step through slides
- **Presenter View** — Alt+F5 (speaker notes on each slide)
- **Hyperlinks** on Demo slide → localhost URLs
- **Section dividers** (colored chapter slides)

Edit `[Student Name]` in `generate_pptx.py` and re-run to regenerate.

---

## 2. Interactive HTML (Reveal.js)

```powershell
cd docs\presentation
# Option A: open file directly in browser
start index.html

# Option B: local server (recommended for links)
python -m http.server 5500
# Open http://localhost:5500
```

### Controls
| Key | Action |
|-----|--------|
| → ↓ Space | Next slide |
| ← ↑ | Previous |
| F | Fullscreen |
| S | Speaker notes window |
| Esc | Overview grid |

### Interactive features
- **Fragment animations** (bullet points appear on click)
- **Nested slides** (vertical navigation in Architecture & Modules)
- **Clickable demo buttons** → Streamlit & FastAPI
- **Slide numbers** (current / total)

---

## Before presenting

1. Start backend: `uvicorn main:app --reload`
2. Start frontend: `streamlit run app.py`
3. Test demo links on slide 12 (HTML) or Demo slide (PPTX)

---

## Slide list (~22 slides)

1. Title  
2. Agenda  
3–4. Problem & Objectives  
5–6. Architecture & Data Flow  
7. Tech Stack  
8–10. Scraper, Sentiment, Bias modules  
11. REST API  
12. **Live Demo** (hyperlinks)  
13. Project Structure  
14. Results  
15. Challenges  
16. Future Work  
17. Thank You  
