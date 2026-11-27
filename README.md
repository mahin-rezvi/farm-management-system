# Farm Management System

A Flask app for farmer registration, farming type selection, and agro product management. The app uses SQLAlchemy and supports a local SQLite database or a managed PostgreSQL or MySQL database for deployment.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd "farmer system"
flask --app main init-db
flask --app main run --debug
```

Open <http://127.0.0.1:5000>. For local development the app creates `farmers.db` in Flask's instance directory. Set `DATABASE_URL` if you want to use a MySQL database instead. The `init-db` command creates the tables and inserts the farm types used by the registration form.

## Deploy to Vercel

Import the repository as a Flask project. Set `DATABASE_URL` for a managed
PostgreSQL or MySQL database, `SECRET_KEY` for signing sessions, and
`FARM_SIGNUP_CODE` for staff registration. Generate independent, random values
for the last two settings and store them as deployment secrets.

Run `flask --app app init-db` once with the production database URL. The command
creates the tables and seeds the farming types. On other WSGI hosts, use the
`Procfile` and set `APP_ENV=production` alongside the same credentials.

Staff accounts can view and manage farmer records. Share the signup code only
with staff who should have this access. The signup form requires the code in
production. New passwords are stored as Werkzeug hashes.
