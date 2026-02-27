# 🏙️ CivicWatch – Community Problems Dashboard
### Nellore, Andhra Pradesh

A Streamlit web app for citizens to report and track community problems on an interactive map.

---

## Features

- 🗺️ **Live Map** — See all reported problems plotted on a dark map of Nellore
- 📝 **Report a Problem** — Submit new issues with location pinning
- 📋 **All Reports** — Browse, upvote, and update status of reports
- 📊 **Analytics** — Charts by category, status, area, and upvotes
- 💾 **Persistent storage** — Reports saved to `reports.json`

## Problem Categories
- 🛣️ Road / Infrastructure
- ⚡ Power / Water Outage
- 🗑️ Garbage / Sanitation
- 🚨 Crime / Safety

---

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

### 3. Open in browser
Visit: http://localhost:8501

---

## Customization

- **Add your city**: Change `CITY_CENTER = [14.4426, 79.9865]` in `app.py` (and update `AREAS`) to your coordinates
- **Add categories**: Extend the `CATEGORIES` dict
- **Add areas**: Extend the `AREAS` list
- **Connect a real database**: Replace `load_reports()` / `save_reports()` with DB calls (SQLite, PostgreSQL, Firebase, etc.)

---

## File Structure
```
community_dashboard/
├── app.py           # Main Streamlit application
├── requirements.txt # Python dependencies
├── README.md        # This file
└── reports.json     # Auto-created on first run (data storage)
```
