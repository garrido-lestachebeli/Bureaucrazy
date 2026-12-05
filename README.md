# Bureaucrazy

You are the clerk. Each request is one sentence: "I want to work for The [organization] as a [role]." Use "an" when the role starts with a vowel. The applicant file and the posted rules come from MySQL. Approve people who meet every rule for that agency and that role. Deny the rest.

A new game posts one requirement for every agency and every position. A day has 5 requests, and the game allows 1 mistake. A clock sits on each request: 2 minutes on day 1, 90 seconds on day 2, 1 minute on day 3, and 40 seconds on day 4. After that it loses about a second or two a day and levels off near 12 seconds. If it runs out before a stamp, that request is a mistake. The server checks the time too, so a late stamp counts as a timeout. Applicants are drawn by band, using the weights stored on each game: by default 60% meet every rule, 30% miss exactly one, and 10% miss two or more. Each decision is stored with the real outcome and the rules the applicant missed. If the incorrect decisions stored for that day are within the limit, the next day starts and the folder gains one new agency rule and one new position rule. Judged requests keep the outcome they had when you answered them. One mistake too many in a day, and the game is lost.

Rules can ask for a minimum age, a license, a minimum number of an asset, past work at an agency, or a minimum number of years of work experience. Overlapping jobs count toward experience separately. Some rules cross categories: an age can require a license, and owning an asset can require experience or past work. A conditional rule applies only when its condition is true. From day 2, a new line can offer two ways through, joined by "or". Either side is enough. Day 1 posts plain rules. Days 2 and 3 add odd checks, such as an exact name, a starting letter, a month a job ended, or an exact asset count. From day 4, new rules ask for counts: vowels, letters, consonants, total assets, kinds of assets, and whole years on file, counting overlapping jobs twice.

The game is backed by a MySQL database. World tables hold agencies, roles, licenses, assets, applicants, and each applicant's licenses, assets, and work history. Game tables hold each game, the rules it posts, the request currently on the desk, and every request the player has judged.

## Layout

- `database/schema.sql` — world tables, game tables, and the open case on the desk
- `database/seed_world.sql` — agencies, roles, licenses, assets, applicants, and requirement types
- `backend/app` — FastAPI service. SQL lives in `repositories`. Rules live in `services`. Routes live in `routers`.
- `frontend` — Vite + React desk
- `tests` — qualification, draw bands, the end-of-day count, and MySQL playthroughs
- `scripts/init_db.py` — creates the database and loads the world data
- `scripts/start_dev_mysql.ps1` — starts a second MySQL server on port 3307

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

`init_db.py` drops and recreates the database named in `MYSQL_DATABASE`, so only point it at a database that can be thrown away. The name must start with `bureaucrazy`.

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

Open http://127.0.0.1:5173. The rule folder has an Agencies tab and a Positions tab, with one page per agency or position. The browser remembers the open game, so reloading the page returns to the same request. The page calls `/api`, and Vite forwards that to port 8001. Port 8000 is left alone because other local programs often use it. If you start uvicorn on a different port, set that same port in `frontend/vite.config.js`.

Interactive API docs are at http://127.0.0.1:8001/docs.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/health` | `{"status": "ok"}` when the API can reach MySQL |
| POST | `/api/games` | Start a game and post its rules |
| GET | `/api/games/{id}` | Day, requests judged, and mistakes |
| GET | `/api/games/{id}/case` | The request on the desk, the rule folder, the applicant file, and the clock |
| POST | `/api/games/{id}/decision` | `{"decision": "approve"}`, `"deny"`, `"timeout"`, or `"developer"` (always stamps the right answer, for demos) |
| GET | `/api/games/{id}/history` | Every judged request with its outcome |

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

Rule tests always run. Database tests use a separate `bureaucrazy_test` database and are skipped when MySQL rejects the login in `.env`.
