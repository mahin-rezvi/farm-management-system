# Farm Management System

A Flask app for farmer registration, farming type selection, and agro product management. The app uses SQLAlchemy and supports a local SQLite database or a managed MySQL database for deployment.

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

## Deploy

Deploy to a Python host that runs WSGI applications. The repository's `Procfile` starts Gunicorn from the Flask application directory. Configure these environment variables in the hosting dashboard:

| Variable | Required | Value |
|---|---|---|
| `APP_ENV` | Yes | `production` |
| `SECRET_KEY` | Yes | A new, random value used to sign login sessions |
| `DATABASE_URL` | Yes | A connection URL for an externally hosted MySQL database, such as `mysql+pymysql://user:password@host:3306/farmers` |

Use the host's build command `pip install -r requirements.txt`. Before the first start, create the empty database on your MySQL provider, then run `cd "farmer system" && flask --app main init-db` once. The database must be reachable from the app host. This project does not include a hosted database or a production deployment.

New accounts store Werkzeug password hashes. Existing plaintext passwords are upgraded to hashes the first time a user logs in.
