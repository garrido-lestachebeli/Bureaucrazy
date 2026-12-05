# Bureaucrazy

You are the clerk. Each request is one sentence: "I want to work for The [organization] as a [role]." Use "an" when the role starts with a vowel. The applicant file and the posted rules come from MySQL. Approve people who meet every rule for that agency and that role. Deny the rest.

A day has 5 requests. The game allows 1 mistake. A clock sits on each request: 2 minutes on day 1, 90 seconds on day 2, 1 minute on day 3, and 40 seconds on day 4. After that it loses about a second or two a day and levels off near 12 seconds. If it runs out before a stamp, that request is a mistake. Every agency and every position starts with one requirement. Some rules cross categories: an age can require a license, and owning an asset can require experience or past work. A conditional rule applies only when its condition is true. From day 2, a new line can offer two ways through, joined by "or". Either side is enough. Day 1 posts plain rules. Days 2 and 3 add odd checks, such as an exact name, a starting letter, a month a job ended, or an exact asset count. From day 4, new rules ask for counts: vowels, letters, consonants, total assets, kinds of assets, and whole years on file, counting overlapping jobs twice. If the incorrect decisions stored for that day are within the limit, the next day starts and the folder gains one new agency rule and one new position rule. Judged requests keep the outcome they had when you answered them. The desk does not close. One mistake too many in a day, and the game is lost.

## Layout

- `database/schema.sql` — world tables, game tables, and the open case on the desk
- `database/seed_world.sql` — agencies, roles, licenses, assets, and applicants
- `backend/app` — FastAPI service. SQL lives in `repositories`. Rules live in `services`.
- `frontend` — Vite + React desk
- `tests` — qualification, draw bands, the end-of-day count, and a MySQL playthrough
- `scripts/init_db.py` — creates the database and loads the world data

## Setup

MySQL 8 must be running. This project expects a local server on port 3306.

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set `MYSQL_PASSWORD` to the local MySQL password. `.env` is not committed.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
python scripts\init_db.py
```

Start the API and the desk in two terminals:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --app-dir backend --port 8001
```

```powershell
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173. The page calls `/api`, and Vite forwards that to port 8001. Port 8000 is left alone because other local programs often use it. If you start uvicorn on a different port, set that same port in `frontend/vite.config.js`.

## If the course MySQL login is rejected

Root on port 3306 may require a password this repo does not store. A second server on port 3307 leaves the MySQL80 service alone:

```powershell
.\scripts\start_dev_mysql.ps1
```

Set `MYSQL_PORT=3307` and leave `MYSQL_PASSWORD` empty in `.env`, then run `python scripts\init_db.py` once. The data directory lives under your temp folder, so start that script again after a reboot.

## Tests

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

Logic tests always run. Tests that play a game use a separate `bureaucrazy_test` database and are skipped when MySQL rejects the login in `.env`.
