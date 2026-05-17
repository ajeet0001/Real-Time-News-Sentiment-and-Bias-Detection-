# Capstone PDF Report (LaTeX)

Academic-style report matching formal TOC structure (Certificate, Declaration, Abstract, numbered chapters).

## Contents structure

| Section | Page style |
|---------|------------|
| Certificate, Declaration, Acknowledgement, Abstract | Roman (ii, iii, …) |
| List of Tables, List of Figures, Contents | Roman |
| Chapters 1–5 | Arabic (1, 2, …) |

### Chapters

1. **Introduction** — Overview, Motivation, Problem Statement, Objectives, Scope, Report Layout  
2. **Technical Background** — NLP, Sentiment, Bias, Web Technologies  
3. **Proposed System** — Architecture, Pipeline, Modules, Deployment  
4. **Practical Implementation** — File structure, API, Code, Testing, Outcome  
5. **Conclusion**

## Build PDF (Windows)

1. Install [MiKTeX](https://miktex.org/download) (includes `pdflatex`)
2. Edit placeholders in `main.tex`: `[Student Name]`, `[Guide Name]`, etc.
3. Run:

```powershell
cd docs\report
.\build_report.ps1
```

Output: **`main.pdf`**

## Build manually

```bash
pdflatex main.tex
pdflatex main.tex
```

## Online (no install)

Upload `main.tex` to [Overleaf](https://www.overleaf.com) → New Project → Upload Project → Recompile.
