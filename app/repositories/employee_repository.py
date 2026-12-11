from typing import Any, Iterable

from Database.db_connection import DatabaseConnection
from app.exceptions.exceptions import DuplicateRecordException


class EmployeeRepository:
    def __init__(self, database: DatabaseConnection) -> None:
        self.database = database

    def search(self, search: str = "", department_id: int | None = None,
               status: str = "", offset: int = 0, limit: int = 25) -> tuple[list[dict], int]:
        clauses = ["e.Is_Deleted = 0"]
        params: list[Any] = []
        if search:
            clauses.append("(e.Employee_Code LIKE ? OR e.First_Name LIKE ? OR e.Last_Name LIKE ? OR e.Email LIKE ?)")
            pattern = f"%{search}%"
            params.extend([pattern, pattern, pattern, pattern])
        if department_id:
            clauses.append("e.Department_Id = ?")
            params.append(department_id)
        if status:
            clauses.append("e.Employee_Status = ?")
            params.append(status)
        where = " AND ".join(clauses)
        with self.database.connect() as db:
            total = db.execute(
                f"SELECT COUNT(*) AS c FROM Employee_Master e WHERE {where}", params
            ).fetchone()["c"]
            rows = db.execute(
                f"""SELECT e.*, d.Department_Name, g.Designation_Name,
                           COALESCE(s.Gross_Salary, 0) Gross_Salary,
                           COALESCE(s.Annual_CTC, 0) Annual_CTC,
                           COALESCE(s.Salary_Grade, 'E') Salary_Grade
                    FROM Employee_Master e
                    JOIN Department_Master d ON d.Department_Id=e.Department_Id
                    JOIN Designation_Master g ON g.Designation_Id=e.Designation_Id
                    LEFT JOIN Employee_Salary_Details s
                      ON s.Employee_Id=e.Employee_Id AND s.Is_Active=1
                    WHERE {where}
                    ORDER BY e.Employee_Id DESC LIMIT ? OFFSET ?""",
                [*params, limit, offset],
            ).fetchall()
        return [dict(row) for row in rows], total

    def get_by_id(self, employee_id: int) -> dict | None:
        with self.database.connect() as db:
            row = db.execute(
                """SELECT e.*, d.Department_Name, g.Designation_Name,
                          s.Basic_Salary, s.HRA, s.Allowances, s.Incentives, s.Deductions,
                          s.Gross_Salary, s.Net_Salary, s.Annual_CTC, s.Salary_Grade
                   FROM Employee_Master e
                   JOIN Department_Master d ON d.Department_Id=e.Department_Id
                   JOIN Designation_Master g ON g.Designation_Id=e.Designation_Id
                   LEFT JOIN Employee_Salary_Details s
                     ON s.Employee_Id=e.Employee_Id AND s.Is_Active=1
                   WHERE e.Employee_Id=? AND e.Is_Deleted=0""",
                (employee_id,),
            ).fetchone()
        return dict(row) if row else None

    def insert(self, data: dict) -> int:
        with self.database.connect() as db:
            if db.execute("SELECT 1 FROM Employee_Master WHERE Employee_Code=?",
                           (data["employee_code"],)).fetchone():
                raise DuplicateRecordException("Employee code already exists.")
            if db.execute("SELECT 1 FROM Employee_Master WHERE Email=?",
                           (data["email"],)).fetchone():
                raise DuplicateRecordException("Email already exists.")
            cursor = db.execute(
                """INSERT INTO Employee_Master
                   (Employee_Code,First_Name,Last_Name,Email,Mobile_Number,Date_Of_Birth,Address,
                    Department_Id,Designation_Id,Employment_Type,Joining_Date,Work_Location,
                    Employee_Status,Skills,Total_Experience,Remarks)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (data["employee_code"], data["first_name"], data["last_name"], data["email"],
                 data.get("mobile_number"), data.get("date_of_birth"), data.get("address"),
                 data["department_id"], data["designation_id"], data["employment_type"],
                 data["joining_date"], data.get("work_location"), data.get("employee_status", "Active"),
                 data.get("skills"), data.get("total_experience", 0), data.get("remarks")),
            )
            employee_id = cursor.lastrowid
            db.execute(
                """INSERT INTO Employee_Salary_Details
                   (Employee_Id,Basic_Salary,HRA,Allowances,Incentives,Deductions,Gross_Salary,
                    Net_Salary,Annual_CTC,Salary_Grade,Effective_From)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (employee_id, data["basic_salary"], data["hra"], data["allowances"],
                 data["incentives"], data["deductions"], data["gross_salary"],
                 data["net_salary"], data["annual_ctc"], data["salary_grade"], data["joining_date"]),
            )
            db.execute("INSERT INTO Audit_Log(Entity_Name,Entity_Id,Action,Details) VALUES (?,?,?,?)",
                       ("Employee", employee_id, "CREATE", f"Created {data['employee_code']}"))
            return employee_id

    def update(self, employee_id: int, data: dict) -> None:
        with self.database.connect() as db:
            duplicate = db.execute(
                "SELECT 1 FROM Employee_Master WHERE Employee_Code=? AND Employee_Id<>?",
                (data["employee_code"], employee_id),
            ).fetchone()
            if duplicate:
                raise DuplicateRecordException("Employee code already exists.")
            db.execute(
                """UPDATE Employee_Master SET Employee_Code=?,First_Name=?,Last_Name=?,Email=?,
                   Mobile_Number=?,Date_Of_Birth=?,Address=?,Department_Id=?,Designation_Id=?,
                   Employment_Type=?,Joining_Date=?,Work_Location=?,Employee_Status=?,
                   Skills=?,Total_Experience=?,Remarks=?,Modified_On=CURRENT_TIMESTAMP
                   WHERE Employee_Id=? AND Is_Deleted=0""",
                (data["employee_code"], data["first_name"], data["last_name"], data["email"],
                 data.get("mobile_number"), data.get("date_of_birth"), data.get("address"),
                 data["department_id"], data["designation_id"], data["employment_type"],
                 data["joining_date"], data.get("work_location"), data.get("employee_status", "Active"),
                 data.get("skills"), data.get("total_experience", 0), data.get("remarks"), employee_id),
            )
            db.execute("UPDATE Employee_Salary_Details SET Is_Active=0 WHERE Employee_Id=?", (employee_id,))
            db.execute(
                """INSERT INTO Employee_Salary_Details
                   (Employee_Id,Basic_Salary,HRA,Allowances,Incentives,Deductions,Gross_Salary,
                    Net_Salary,Annual_CTC,Salary_Grade,Effective_From)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (employee_id, data["basic_salary"], data["hra"], data["allowances"],
                 data["incentives"], data["deductions"], data["gross_salary"],
                 data["net_salary"], data["annual_ctc"], data["salary_grade"], data["joining_date"]),
            )
            db.execute("INSERT INTO Audit_Log(Entity_Name,Entity_Id,Action) VALUES (?,?,?)",
                       ("Employee", employee_id, "UPDATE"))

    def set_deleted(self, employee_id: int, deleted: bool) -> None:
        with self.database.connect() as db:
            db.execute(
                """UPDATE Employee_Master SET Is_Deleted=?,Employee_Status=?,
                   Deleted_On=CURRENT_TIMESTAMP WHERE Employee_Id=?""",
                (1 if deleted else 0, "Inactive" if deleted else "Active", employee_id),
            )

    def set_status(self, employee_id: int, active: bool) -> None:
        with self.database.connect() as db:
            db.execute("UPDATE Employee_Master SET Is_Active=?,Employee_Status=? WHERE Employee_Id=?",
                       (1 if active else 0, "Active" if active else "Inactive", employee_id))
