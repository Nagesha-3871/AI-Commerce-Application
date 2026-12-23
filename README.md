# E-Commerce Product Crawler (AI-Powered)

A 3-part product data pipeline: fetch raw data, analyze with AI, and display in an interactive dashboard.

## Badges

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://python.org)
[![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup-Scraping-green.svg)](https://www.crummy.com/software/BeautifulSoup/)
[![Gemini](https://img.shields.io/badge/Gemini-AI--Analysis-green.svg)](https://ai.google.dev)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57.svg)](https://www.sqlite.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-orange.svg)](https://streamlit.io)
[![Plotly](https://img.shields.io/badge/Plotly-Graphs-30404D.svg)](https://plotly.com/python/)

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core language |
| Requests | HTTP fetching |
| BeautifulSoup | HTML parsing |
| SQLite | Data storage (zero setup) |
| Streamlit | Interactive dashboard |
| Google GenAI SDK | AI categorization + data Q&A |
| Plotly | Graphs (histogram, pie, scatter, bar) |
| pandas | Data manipulation + CSV export |
| python-dotenv | Secure API key management |

## Features

- **Part 1 — Raw Data:** Fetches 1,000 products from 50 pages. Displays in a 5-per-row grid with images, price, rating, and category.
- **Part 2 — AI Analysis:** One-click AI categorization (Gemini). Generates 4 graphs (price distribution, category pie, rating vs price scatter, top 10 expensive). Includes a chat box to ask questions about your data.
- **Part 3 — Dashboard:** Key metrics (total, avg, min, max, rating). Category breakdown with percentages. Price segments (budget/mid/premium). CSV download button always available.

## Project Structure

```
E-commerce/
├── fetch.py              # Part 1: Scrape + save to SQLite
├── analyze.py            # Part 2: Graphs + AI chat logic
├── app.py                # Part 3: Streamlit dashboard (3 tabs)
├── main.py               # Entry point (calls all 3)
├── .env                  # GEMINI_API_KEY (NOT pushed)
├── .gitignore            # Protects .env and .db
├── requirements.txt      # Dependencies
├── products.db           # SQLite (auto-created, NOT pushed)
└── README.md
```

## How to Run

### 1. Install
```
pip install -r requirements.txt
```

### 2. Create `.env`
```
GEMINI_API_KEY=your_key_here
```

### 3. Run Everything
```
python main.py all
```

### Or Run Steps Individually
```
python main.py fetch        # Fetch 1000 products
python main.py analyze      # AI categorize
python main.py dashboard    # Open dashboard only
python main.py reset        # Clear database
```

## What I Learned

- Web scraping with requests + BeautifulSoup (CSS selectors, encoding fixes)
- SQLite for zero-setup data storage
- AI-powered data categorization (Gemini API, batch processing, retry logic)
- AI-powered data Q&A (sending dataset context + user question to LLM)
- Plotly for interactive graphs in Streamlit
- Secure API key management (.env + .gitignore)
- Multi-tab Streamlit dashboard design
- Rate limiting and error handling in production code

## Author

**Nagesha** — Bengaluru, India


