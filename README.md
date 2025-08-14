# Openbiz Assignment – Udyam Steps 1 & 2 (Full Working Scaffold)

This ZIP contains a **working, end‑to‑end project** for the Openbiz assignment:
- **Scraper (Python + BeautifulSoup)** to extract form structure (with a robust fallback schema).
- **Backend (FastAPI + SQLAlchemy)** to validate & store submissions (SQLite by default; **easily switchable to PostgreSQL**).
- **Frontend (Next.js + TypeScript)** that **dynamically renders** the form from the schema, does client‑side validation, shows a **2‑step progress tracker**, and **auto‑fills State/City from PIN code**.

> You can run everything locally (no external dependencies required, SQLite default). For PostgreSQL, use the provided Docker compose or point `DATABASE_URL` to your DB.

## Quick Start (Local, simplest)

### 0) Prerequisites
- Node.js 18+
- Python 3.10+
- (Optional) Docker Desktop, if you want PostgreSQL in containers

### 1) Install & run the **backend**
```bash
cd backend
python -m venv .venv && . .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# (Optional) set a custom DB, otherwise SQLite file ./data/app.db is used
# export DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/openbiz
python app/main.py
```
The API will run at **http://localhost:8000**

### 2) Install & run the **frontend**
```bash
cd ../frontend
npm install
npm run dev
```
Open **http://localhost:3000**

### 3) (Optional) Run the **scraper**
```bash
cd ../scraper
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python scrape_udyam.py
# This updates ../schema/udyam_steps_1_2.json (used by backend)
```

## PostgreSQL via Docker (Bonus)
```bash
# at project root
docker compose up --build
```
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Postgres: port 5432 (db: `openbiz`, user: `postgres`, pass: `postgres`)

## Folder Structure
```
openbiz-udyam-assignment/
├─ schema/                 # JSON schema shared by backend+frontend
├─ scraper/                # Web scraper (Python)
├─ backend/                # FastAPI + SQLAlchemy (SQLite default; PG ready)
├─ frontend/               # Next.js + TypeScript
├─ docker-compose.yml
└─ README.md
```

## What’s Implemented (per assignment)
- **Scraping**: `scraper/scrape_udyam.py` extracts inputs + basic rules from the Udyam page (with graceful fallback) ✔
- **Responsive UI**: Next.js app renders fields from JSON schema; **mobile‑first** styles; **progress tracker** ✔
- **Real‑time Validation**: Regex‑based PAN/Aadhaar/OTP/mobile; Email format ✔
- **Backend API**: `/schema`, `/validate`, `/submit`; stores to DB ✔
- **DB Schema**: `Applicant` model captures key fields; **hashes Aadhaar** before storing ✔
- **Testing**: `backend/tests/test_validation.py` covers PAN/Aadhaar/OTP ✔
- **Deployment**: Dockerfiles + `docker-compose.yml` (frontend, backend, postgres) ✔

> NOTE: This project does **not** attempt to bypass OTP or auto‑submit to the government portal. It only **mimics** Steps 1 & 2 UI/validation for learning, per the assignment.
