# Matab Clinic Management System

Matab is a full-stack clinic management project with a Django REST API backend and a React + Vite frontend. It helps manage patients, drugs, prescriptions, inventory, and finance reports in one place.

## What this project does

- User registration, login, and logout with DRF token authentication
- Patient management with list, create, edit, delete, detail view, and debt payment
- Drug management
- Warehouse and inventory item management
- Inventory stock operations for adding stock and recording transactions
- Prescription creation and patient-specific prescription history
- Finance reports for daily, monthly, yearly summary and monthly income

## Tech stack

- Backend: Django, Django REST Framework, `django-cors-headers`
- Frontend: React, Vite, Axios, React Router
- Database: SQLite for local development

## Project structure

```text
matab/
├── clinic/         # Django backend
├── frontend-app/   # React frontend
├── .env.example    # Safe example environment variables
├── .gitignore
├── requirements.txt
└── README.md
```

## Environment variables

This repo is set up to use a single root `.env` file.

1. Create a real env file from the example:

```bash
cp .env.example .env
```

2. Update the values inside `.env`.

Important variables:

- `DJANGO_SECRET_KEY`: Django secret key. Keep this private.
- `DJANGO_DEBUG`: `True` for local development, `False` for production.
- `DJANGO_ALLOWED_HOSTS`: Comma-separated Django allowed hosts.
- `DJANGO_CORS_ALLOWED_ORIGINS`: Comma-separated frontend origins allowed to call the API.
- `VITE_API_BASE_URL`: Backend base URL for the frontend.

Do not commit your real `.env` file.

## Backend setup

Use Python 3.11 or close to it.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd clinic
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The backend runs at `http://127.0.0.1:8000/`.

## Frontend setup

Open a second terminal:

```bash
cd frontend-app
npm install
npm run dev
```

The frontend runs at `http://127.0.0.1:5173/`.

## How to run the project locally

1. Start the Django backend from `/Users/sepehrghias/Desktop/matab/clinic`
2. Start the React frontend from `/Users/sepehrghias/Desktop/matab/frontend-app`
3. Open the frontend in your browser
4. Register a user or create one with Django admin

## Notes before pushing to GitHub

- Keep `.env` private
- Keep `venv/`, `node_modules/`, `dist/`, and `db.sqlite3` out of Git
- If you already used the old hardcoded secret key anywhere public, rotate it and use a new one in `.env`
- If you want sample data in GitHub, use fixtures instead of committing your local database

## Useful commands

Backend tests:

```bash
cd clinic
python manage.py test
```

Frontend production build:

```bash
cd frontend-app
npm run build
```

## API and auth notes

- Most API routes are protected by token authentication
- Login endpoint: `/account/login/`
- Register endpoint: `/account/register/`
- Main backend routes are under `/api/`

## Suggested first GitHub commit flow

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

If Git tells you that `db.sqlite3`, `.env`, `venv`, or `node_modules` are being tracked, stop and remove them from Git before pushing.
