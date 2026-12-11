# WorkForce Pro

Enterprise Workforce & Payroll Analytics Management System built with FastAPI, SQLite, HTML, CSS and JavaScript.

## Run locally

```bat
setup.bat
run.bat
```

Manual:

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

- Application: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- Demo login: `admin` / `Admin@123`

The database is initialized automatically in `Database/workforce.db` and contains 200 fictional employees and 12 months of payroll history.
