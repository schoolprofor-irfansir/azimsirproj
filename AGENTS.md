# AGENTS.md

School management SaaS ("BrightLoop"): FastAPI + PostgreSQL backend, vanilla static HTML/JS frontend. No build step, no tests, no lint/CI config.

## Layout

- `app/` — FastAPI backend. `main.py` is the entrypoint; one `APIRouter` per file in `app/routers/` (all wired up in `app/main.py`). All models live in `app/models.py` (no per-model files).
- `app/services/` — AI pipeline (langgraph): notes PDF/images → OCR → Groq LLM → worksheet/flashcard JSON stored in `aicontent` (JSONB). Two compiled graphs in `graph.py` (`graph` for content generation, `assignment_check` for grading student submissions).
- `frontend/` — static pages + `js/` + `css/`, mounted at `/static`. Pages link each other as `/static/<page>.html`; only `/` serves `frontend/index.html` directly. Frontend calls the API with relative URLs and `Authorization: Bearer <token>` (token in `localStorage.access_token`).
- `uploads/`, `pdf_images/`, `processed/` — runtime artifacts (gitignored). Served at `/uploads`.

## Commands

Run everything from the repo root (import package `app`, relative paths `uploads/` / `pdf_images/` are assumed):

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload     # http://127.0.0.1:8000/ (login page), API docs at /docs
python -m app.create_admin        # interactive seed: creates admin (+ Users row)
python -m app.create_subjects     # interactive seed: creates subjects
```

- Python 3.12. `requirements.txt` pins `paddlepaddle-gpu==3.2.0` via the cu126 extra index — it is a CUDA 12.6 GPU wheel. On CPU-only machines swap in the CPU `paddlepaddle` build or install will fail/be huge.
- No test suite. `app/test.py` is a stray Jupyter notebook saved with a `.py` extension, not tests. Verify changes with `python -c "import app.main"` (needs DB + env) or by hitting endpoints through the frontend/docs.
- No Alembic/migrations. `app/main.py` runs `Base.metadata.create_all(bind=engine)` at import time — it creates missing tables only and never alters existing ones. Column changes to existing tables require manual SQL.

## Environment

`.env` (gitignored) must define — all read via `os.getenv` after `load_dotenv()`:

- `POSTGRE_SERVER` — SQLAlchemy URL (must be Postgres; models use `JSONB`). Example shape: `postgresql+psycopg://user:pass@host:5432/dbname`.
- `SECRET_KEY` — JWT signing key (HS256).
- `GROQ_KEY` — Groq API key for the LLM pipeline.

`.env.example` is tracked in git and contains what look like real credentials — don't copy them into `.env` blindly, and don't propagate them further.

## Gotchas / non-obvious behavior

- Importing `app.main` requires a **live Postgres** (`create_all` runs at import) and `echo=True` is set on the engine, so all SQL is logged to stdout.
- Importing `app.main` pulls in the whole AI pipeline: `main.py` → `show_chapters`/`assignments` → `services/graph.py` → `nodes.py`, and `services/paddle.py` constructs `PaddleOCR` at module import while `llm.py`/`nodes.py` construct Groq clients at module import (needs `GROQ_KEY`). So even `python -c "import app.main"` loads OCR models — expect it to be slow and to require the env above.
- Namespace packages: no `__init__.py` anywhere — always run as `uvicorn app.main:app` / `python -m app.<script>` from the repo root, never `python app/main.py`.
- Long-running AI work is in-process FastAPI `BackgroundTasks`, not a queue: `POST /student/assignments/{id}/submit` sets status `checking` and runs OCR+LLM grading in the background; status ends `passed`/`failed` (`pending` → `checking` → …). Content generation is triggered the same way from `show_chapters.py` via `generate_content`.
- DB session style is inconsistent: most routers use `Depends(get_db)`, some (e.g. `subjects.py`) open a raw `Session()` and close it manually; background pipeline code manages its own session. Match the file you're editing.
- Auth: login at `/login` queries `Admin`/`Teacher`/`Student`/`Parent` directly (the `Users` table is only used for notification recipients/permission boards, not login). Guards live in `app/auth/jwt_handler.py` (`get_current_teacher/student/parent/admin` — `isinstance` checks); `app/auth/security.py` is an empty file. Token payload is `{id, role}`; sessions last 1440 min.
- Passwords use passlib `bcrypt` `CryptContext`; JWT via `python-jose`.
- Schema quirk: `WorksheerResponse` (typo) in `schemas.py` is the real name used by `worksheets.py` — don't "fix" one side without the other.
- Models use Postgres-specific dialect bits (`JSONB`) and naive `datetime.utcnow` defaults.
- `.env`, `uploads/`, `pdf_images/`, `processed/` are gitignored; `neue_worksheet.pdf` and `pdf_images/` in the tree are local artifacts.

## Frontend notes

- Plain HTML/JS, no framework or bundler — edit files directly under `frontend/`; they are served as-is at `/static`.
- Auth flow: after login the token is stored in `localStorage.access_token`; JS sends `Authorization: Bearer` headers (see `frontend/js/login.js`).
- `frontend/index.html` is the login page and the only page served outside `/static`.
