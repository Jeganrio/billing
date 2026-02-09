# Billing System

A simple FastAPI-based billing application.

## Setup
1. Copy .env.example to .env and fill in SMTP details (for email sending).
2. Install dependencies: `pip install -r requirements.txt`
3. Run migrations (optional): `alembic init migrations` then configure alembic.ini, create migration with `alembic revision --autogenerate`, apply with `alembic upgrade head`. Alternatively, tables are created on startup.
4. Run the app: `uvicorn app.main:app --reload`
5. Access at http://127.0.0.1:8000/billing for the billing page.
6. For products CRUD: Use API at /products (GET, POST, PUT, DELETE).
7. Seeding: Sample products are added on first run.
8. Testing: Use the billing form. Emails are sent async. If change can't be made exactly with available denominations, it uses greedy and notes remainder (but assumes possible).
9. Assumptions: See code comments. No auth, basic error handling.

## Special Instructions# Billing System

A simple FastAPI-based billing application.

## Setup
1. Copy .env.example to .env and fill in SMTP details (for email sending).
2. Install dependencies: `pip install -r requirements.txt`
3. Run migrations (optional): `alembic init migrations` then configure alembic.ini, create migration with `alembic revision --autogenerate`, apply with `alembic upgrade head`. Alternatively, tables are created on startup.
4. Run the app: `uvicorn app.main:app --reload`
5. Access at http://127.0.0.1:8000/billing for the billing page.
6. For products CRUD: Use API at /products (GET, POST, PUT, DELETE).
7. Seeding: Sample products are added on first run.
8. Testing: Use the billing form. Emails are sent async. If change can't be made exactly with available denominations, it uses greedy and notes remainder (but assumes possible).
9. Assumptions: See code comments. No auth, basic error handling.

## Special Instructions
- For email: Use Gmail app password if 2FA enabled.
- DB: SQLite file `billing.db` created automatically.
- Run without issues: Ensure Python 3.10+. If using Python 3.13, the updated dependencies support it.
- If installation fails on older Python versions, downgrade dependencies as needed.
- For email: Use Gmail app password if 2FA enabled.
- DB: SQLite file `billing.db` created automatically.
- Run without issues: Ensure Python 3.10+.