# AI Job-Hunt Engine

Automates the boring part of a remote job search. It pulls live remote roles, filters them down to the jobs you actually want, and saves a clean daily snapshot you can review in seconds — the foundation for AI-tailored applications.

## Why
Manually checking 10 job boards every day is slow and easy to skip. This does the searching for you and keeps an organized record, so you can spend your energy on *applying well* instead of *hunting*.

## Roadmap
- [x] **Stage 1** — Fetch + filter remote jobs from a public API, save to CSV/JSON
- [ ] **Stage 2** — AI scores each job's fit and drafts a tailored cover letter
- [ ] **Stage 3** — FastAPI + dashboard to browse roles and track applications
- [ ] **Stage 4** — Scheduled daily run with an email / Telegram digest

## Setup
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1   # Windows PowerShell
pip install -r requirements.txt
python job_hunt.py
```

## How it works (Stage 1)
1. Queries the [Remotive](https://remotive.com/) public jobs API for each of your target roles.
2. De-duplicates results and keeps only locations you can work from.
3. Sorts by most recently posted and prints the top matches.
4. Saves the full list to `data/jobs_<date>.csv` and `.json`.

Edit `SEARCH_TERMS` and `LOCATION_ALLOWLIST` at the top of `job_hunt.py` to tune it to you.

## Tech
Python · Requests · Remotive public API. *(Coming next: OpenAI/Anthropic for tailored applications, FastAPI for the dashboard.)*
