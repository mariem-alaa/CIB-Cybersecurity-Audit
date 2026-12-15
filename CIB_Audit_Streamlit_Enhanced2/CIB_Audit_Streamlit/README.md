# CIB Egypt — Cybersecurity Audit Checklist (BINF 711)

Interactive, bilingual (English / Arabic) audit workspace for a simulated assessment of CIB Egypt's retail digital banking.
32 items · 6 functional domains · NIST CSF 2.0 + PCI DSS v4.0.1.

## Run locally (no terminal needed on Windows)
Double-click `run_app.bat`.

## Run locally (terminal)
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Deploy (required for submission)
1. Push `app.py`, `i18n.py`, `checklist.json`, `requirements.txt` and `.streamlit/config.toml` to a GitHub repo.
2. On [Streamlit Community Cloud](https://share.streamlit.io/) choose **Create app**, pick the repo, entry point `app.py`.
3. Open the public URL in a private window before the grading session.

## What's inside
| Tab | Purpose |
|---|---|
| Dashboard | KPIs, progress per domain, top priorities |
| Audit workspace | Item list + detail panel: audit question, exact standard reference, tickable verification steps, interview outcome |
| Action plan | Gaps ordered by urgency then severity; CSV / Markdown / printable HTML export |
| Standards | Register of all 32 controls with official source links |
| About | How to use it in the TA session and how prioritization works |

## Files
- `app.py` — application · `i18n.py` — English/Arabic strings and display constants
- `checklist.json` — the 32 items (all seven mandatory fields + structured risk/urgency, NIST function/category/outcome text, Arabic title/question/justification)
- `.streamlit/config.toml` — theme

## Notes
- Session-only storage: export the JSON before closing the tab, import it to continue.
- Arabic covers the interface, titles, audit questions and justifications. Action items and quoted standard text stay in English.
- NIST outcome statements were checked against NIST CSWP 29; statements shortened with “…” are completed in the PDF. PCI DSS text is licensed, so only the requirement number/title is shown.
- Academic simulation: no real CIB audit was performed. Do not enter real bank data.
