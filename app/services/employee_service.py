from decimal import Decimal

from Database.db_connection import DatabaseConnection
from app.models.salary_calculator import SalaryCalculator
from app.repositories.employee_repository import EmployeeRepository
from app.exceptions.exceptions import ValidationException, EmployeeNotFoundException


class EmployeeService:
    def __init__(self, database: DatabaseConnection) -> None:
        self.repository = EmployeeRepository(database)

    def list_employees(self, search="", department_id=None, status="", page=1, page_size=25):
        page = max(1, int(page))
        page_size = min(100, max(1, int(page_size)))
        offset = (page - 1) * page_size
        rows, total = self.repository.search(search, department_id, status, offset, page_size)
        return {
            "items": rows,
            "page": page,
            "page_size": page_size,
            "total": total,
            "pages": (total + page_size - 1) // page_size,
        }

    def get_employee(self, employee_id: int):
        employee = self.repository.get_by_id(employee_id)
        if not employee:
            raise EmployeeNotFoundException("Employee not found.")
        return employee

    def save_employee(self, payload: dict, employee_id: int | None = None) -> int:
        basic = Decimal(str(payload["basic_salary"]))
        calculated = SalaryCalculator.calculate(
            basic, payload["hra"], payload["allowances"],
            payload["incentives"], payload["deductions"],
        )
        if calculated["gross"] < 0:
            raise ValidationException("Gross salary cannot be negative.")
        data = {**payload,
                "gross_salary": float(calculated["gross"]),
                "net_salary": float(calculated["net"]),
                "annual_ctc": float(calculated["annual_ctc"]),
                "salary_grade": calculated["grade"]}
        if employee_id:
            self.repository.update(employee_id, data)
            return employee_id
        return self.repository.insert(data)

    def delete_employee(self, employee_id: int) -> None:
        self.get_employee(employee_id)
        self.repository.set_deleted(employee_id, True)

    def restore_employee(self, employee_id: int) -> None:
        self.repository.set_deleted(employee_id, False)

    def set_status(self, employee_id: int, active: bool) -> None:
        self.get_employee(employee_id)
        self.repository.set_status(employee_id, active)
