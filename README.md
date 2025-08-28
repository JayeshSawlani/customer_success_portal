# Customer Success Portal

A minimal Flask-based Customer Success Portal that demonstrates:
- Customer Support & Success (ticketing, priorities, escalation stub)
- Client Communication & Relationship Management (live help/chat stub)
- Product Training & Onboarding (guided onboarding page)
- Documentation & Knowledge Base Writing (markdown-powered KB)
- Problem-Solving & Conflict Resolution (status updates, priorities)

## Tech Stack
- Frontend: HTML, CSS
- Backend: Python (Flask)
- Database: SQLite by default (use `DATABASE_URL` to switch to Oracle)
- Additional: Rule-based chatbot, Markdown for KB

## 1) Setup

```bash
# in a fresh virtual environment (recommended)
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

> If you plan to use **Oracle**, install the driver and set `DATABASE_URL`:
```bash
pip install cx_Oracle
# Ensure Oracle Instant Client is installed and on PATH/LD_LIBRARY_PATH.
# Example env:
# export DATABASE_URL="oracle+cx_oracle://USER:PASSWORD@HOST:1521/?service_name=ORCLPDB1"
```

## 2) Run (development)
```bash
# Optional: copy .env
cp .env.example .env  # then edit if needed

# Initialize database and seed demo content
python seed.py

# Start the server
python app.py
```

Visit http://127.0.0.1:5000

## 3) Project Structure
```
customer_success_portal/
├─ app.py
├─ models.py
├─ chatbot.py
├─ seed.py
├─ requirements.txt
├─ .env.example
├─ README.md
├─ static/
│  ├─ styles.css
│  └─ app.js
└─ templates/
   ├─ base.html
   ├─ index.html
   ├─ onboarding.html
   ├─ tickets.html
   ├─ new_ticket.html
   ├─ ticket_detail.html
   ├─ kb.html
   ├─ kb_article.html
   └─ chat.html
```

## 4) Switching to Oracle
- Install `cx_Oracle`
- Install Oracle Instant Client (per Oracle docs)
- Set `DATABASE_URL` env var, e.g.:
  `oracle+cx_oracle://USER:PASSWORD@HOST:1521/?service_name=ORCLPDB1`
- Run `python seed.py` to initialize tables & demo records.

## 5) Notes
- This is a teaching/demo project: keep security keys secret in production.
- For production deployments, add a proper WSGI server (e.g., gunicorn) and a real auth system.
