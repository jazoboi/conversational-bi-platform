# Conversational BI & Natural Language Analytics Platform

> Natural language interface for enterprise analytics — ask questions in English, get SQL + interactive charts.

## Role
**Lead AI Solutions Architect** — Designed end-to-end architecture, LLM integration, and visualization engine.

## Overview
A platform allowing non-technical users to query enterprise datasets via natural language. Integrates Databricks Genie with a custom GPT-driven chart recommender to auto-generate SQL and interactive Plotly visualizations from plain-English questions.

## Architecture
```
User Query (NL) → LLM Intent Parser → SQL Generator → Databricks Genie API
                                                          ↓
                              Chart Recommender ← Query Results (DataFrame)
                                    ↓
                           Plotly Visualization → Dash UI
```

## Key Features
- **Natural Language to SQL** — GPT-4o translates user intent into optimized Spark SQL
- **Intelligent Chart Selection** — Recommender engine picks the best visualization type
- **Multi-Dataset Support** — Routes queries to the correct Genie Space automatically
- **Conversation Memory** — Maintains context across follow-up questions
- **Role-Based Access** — Inherits Unity Catalog permissions seamlessly

## Tech Stack
| Layer | Technology |
|-------|-----------|
| Frontend | Dash, Plotly |
| LLM | GPT-4o (Azure OpenAI) |
| Data | Databricks, Spark SQL, Unity Catalog |
| Backend | Python, FastAPI |
| Auth | Azure AD / SSO |

## Impact
- Reduced analyst query turnaround from **hours to seconds**
- Adopted by **200+ internal users** across 6 departments
- Eliminated **~60% of ad-hoc SQL requests** to the data team

## Project Structure
```
src/
├── genie_client.py      # Databricks Genie Space API wrapper
├── nl_query_engine.py   # NL → SQL translation pipeline
├── chart_recommender.py # Visualization type selection
├── app.py               # Dash application entry point
└── utils.py             # Shared helpers
config/
└── settings.py          # Environment & connection config
```

## Setup
```bash
pip install -r requirements.txt
cp config/.env.example config/.env  # Add your credentials
python src/app.py
```

## License
MIT
