# FinSight – AI Close & Audit Assistant
*ICAI AICA Level-2 Capstone Project · CA Nilesh Ladha*

**Live app:** _add your Streamlit link here after deployment_

FinSight reads 24 months of trial balances and GL transactions (exported from any ERP or Tally as Excel). It learns what is **normal** for every account, flags what is not, explains why, runs audit analytics and drafts the MIS commentary. A Chartered Accountant reviews every AI output before it is used.

## Run it (Windows)

**Easiest:** double-click `run_app.bat`. The first run installs everything (about 3–5 minutes). After that it starts in a few seconds and opens in your browser.

**Manual:**
```
cd ICAI_Claude\finsight
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

**Gemini key (optional but recommended):** get a free key at https://aistudio.google.com/apikey and paste it into the sidebar, or copy `.env.example` to `.env` and put the key there. Without a key the app still runs, and the AI text uses offline templates.

## Run it on a server (for ICAI or any organisation)
FinSight is a standard Python web app with no dependency on the author's computer or accounts.
```
docker build -t finsight .
docker run -p 8501:8501 -e GEMINI_API_KEY=<organisation key> finsight
```
- **AI key:** pass the organisation's own Gemini key as `GEMINI_API_KEY`, or leave it out. Users can then paste their own key in the sidebar, or use the offline mode.
- **Per-session limit:** `AI_CALLS_PER_SESSION` (default 40) caps AI calls per browser session.
- **Uploaded data:** files are processed in memory for the user's session only. Nothing is written to disk or shared between users.
- **Saving work (optional):** set `SUPABASE_URL` and `SUPABASE_KEY` to save the review trail to a Supabase database in private workspaces (see `SUPABASE_SETUP.md`). Without them, the trail stays in the session and is downloadable as CSV.
- **Before members use it with real client data,** add single sign-on in front of the app (for example, a reverse proxy with the organisation's login) and complete a DPDP Act / information-security review.

## What it does

| Page | Features | Technique |
|---|---|---|
| Data & Mapping | Upload COA / TB / GL / Budget; AI maps new accounts to Schedule III heads | Gemini + keyword fallback |
| Dashboard | KPIs, revenue / EBITDA trend, cost structure, ratios, DSO, variance heatmap; Monthly / Quarterly toggle | pandas, Plotly |
| Variance Analysis | Expected value and normal range per account from its own history; Red / Amber / Green; comparison with a fixed Excel rule; drill-down to parties and entries; AI commentary | Seasonal-naive with trend, robust z-score (MAD) |
| Trends & Forecast | Seasonal profile, growth, seasonality strength, 1–6 month forecast with 80/95% bands, back-test accuracy | Holt-Winters exponential smoothing (statsmodels) |
| Audit Analytics | High-risk journal entries; exact and fuzzy duplicate payments; missing recurring entries; approval-limit splitting; Benford's Law; AI-drafted audit observations | Isolation Forest (scikit-learn) + red-flag rules; rapidfuzz; Nigrini MAD |
| Ask Your Financials | Plain-English Q&A on the loaded figures | Gemini, answering only from the data provided |
| Review & Report | Executive summary, Accept / Edit / Reject review trail, one-click Word MIS & audit pack; optional cloud workspace that saves decisions to Supabase | python-docx, Supabase REST API |

## Data
`generate_data.py` creates a fictional company, *Shakti Precision Components Pvt Ltd*, with data from Apr-2024 to Mar-2026. Issues are planted in it so the demo always has findings. The list is in `data/planted_issues.txt`, for your reference only.

To use your own data, keep the same column names (see *Required columns* on the Data page).

## Project structure
```
app.py               Streamlit user interface
generate_data.py     Dummy data generator
engine/loader.py     Load, validate, shape (monthly / quarterly, P&L summary)
engine/variance.py   History-based variance and drivers
engine/trends.py     Seasonality and forecasting
engine/anomalies.py  Isolation Forest, Benford, approval-limit splitting
engine/duplicates.py Exact and fuzzy duplicate payments
engine/recurring.py  Learned recurring entries and missing accruals
engine/ai.py         Gemini prompts with offline fallbacks
engine/report.py     Word MIS pack and review log
engine/storage.py    Optional Supabase cloud saving (workspace = name + passcode)
```

## Responsible AI
- AI never posts entries or changes figures. All numbers come from deterministic code; AI writes only the narrative.
- Every AI output is accepted, edited or rejected by a named reviewer, with a timestamped log (human oversight, ISO/IEC 42001).
- Only aggregated figures and the specific entries being explained are sent to Gemini. Use dummy or anonymised data, because Google may use prompts sent on its free tier to improve its products.
