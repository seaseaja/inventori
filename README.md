# Sistem Informasi Inventori

![tests](https://github.com/seaseaja/inventori/actions/workflows/tests.yml/badge.svg)

An inventory management web app built with **FastAPI**, **SQLModel** and Jinja2 templates.

## Features

- Register / login (PBKDF2-SHA256 password hashing, signed session cookies, session reset on login)
- Item CRUD with duplicate-code check and server-side validation
- Search by name, sort by any column (whitelisted), filter by low stock (< 10)
- Summary cards: item count, total stock value, low-stock count
- CSV export
- Works with SQLite (default), MySQL or PostgreSQL
- Automated tests with pytest + GitHub Actions

## Tech

Python 3.13 · FastAPI · SQLModel / SQLAlchemy 2 · Jinja2 · Starlette sessions · pytest

## Run locally

```bash
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # macOS/Linux: cp .env.example .env  — then set SECRET_KEY
uvicorn main:app --reload
```

Open http://127.0.0.1:8000, register an account and start adding items.
Tables are created automatically on startup.

To use MySQL or PostgreSQL instead of SQLite, set `DATABASE_URL` in `.env` (examples in `.env.example`).

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Project structure

```
main.py        app setup and item routes
auth.py        register / login / logout and the login guard
models.py      SQLModel tables (barang, users)
database.py    engine and session
templates/     Jinja2 pages
static/        CSS
tests/         pytest suite
migrate.py     one-off PostgreSQL → MySQL copy
```
