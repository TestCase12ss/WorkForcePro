# WorkForce Pro Architecture

The application uses presentation, API, service, repository, data access and domain layers. FastAPI routes delegate to services; services implement reusable business rules and repositories execute parameterized SQLite operations.

- Presentation: Jinja page and ES6 static assets
- API: `app/api`-style REST handlers in `app/main.py`
- Services: salary and employee workflows
- Repositories: dashboard, employee and payroll persistence
- Data access: `Database/db_connection.py`
