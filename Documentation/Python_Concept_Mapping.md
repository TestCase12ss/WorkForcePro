# Python Concept Mapping

| Concept | Project usage | File / symbol |
|---|---|---|
| Decimal arithmetic | Payroll monetary accuracy | `app/models/salary_calculator.py`, `SalaryCalculator` |
| Classes and inheritance | Domain and reusable service organization | `app/services/employee_service.py`, `EmployeeService` |
| Collections and comprehensions | Analytics and chart transformation | `app/repositories/dashboard_repository.py` |
| Context managers | SQLite connection lifecycle | `Database/db_connection.py`, `DatabaseConnection.connect` |
| Exception handling | Centralized API/domain errors | `app/exceptions/exceptions.py` |
| Generators | Batch-ready payroll and import processing | Repository and import iteration patterns |
| Decorators / functools | Reusable execution metadata infrastructure | `app/decorators` extension point |
| Pydantic validation | Server-side employee validation | `app/schemas/employee_schemas.py` |
| JWT and password hashing | Secure authentication | `app/core/security.py` |
