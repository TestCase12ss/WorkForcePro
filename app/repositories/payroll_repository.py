from Database.db_connection import DatabaseConnection
from app.exceptions.exceptions import PayrollException


class PayrollRepository:
    def __init__(self, database: DatabaseConnection) -> None:
        self.database = database

    def list_payroll(self, month: str = "", status: str = "", limit: int = 100, offset: int = 0):
        clauses, params = ["p.Is_Deleted=0"], []
        if month:
            clauses.append("p.Salary_Month=?")
            params.append(month)
        if status:
            clauses.append("p.Status=?")
            params.append(status)
        where = " AND ".join(clauses)
        with self.database.connect() as db:
            total = db.execute(f"SELECT COUNT(*) c FROM Payroll_Master p WHERE {where}", params).fetchone()["c"]
            rows = db.execute(
                f"""SELECT p.*, e.Employee_Code,e.First_Name,e.Last_Name,d.Department_Name
                    FROM Payroll_Master p JOIN Employee_Master e ON e.Employee_Id=p.Employee_Id
                    JOIN Department_Master d ON d.Department_Id=e.Department_Id
                    WHERE {where} ORDER BY p.Salary_Month DESC,p.Payroll_Id DESC LIMIT ? OFFSET ?""",
                [*params, limit, offset],
            ).fetchall()
        return [dict(row) for row in rows], total

    def calculate_month(self, month: str) -> int:
        with self.database.connect() as db:
            existing = db.execute(
                "SELECT COUNT(*) c FROM Payroll_Master WHERE Salary_Month=?", (month,)
            ).fetchone()["c"]
            if existing:
                raise PayrollException("Payroll already exists for this salary month.")
            employees = db.execute(
                """SELECT e.Employee_Id,s.Basic_Salary,s.HRA,s.Allowances,s.Incentives,s.Deductions,
                          s.Gross_Salary,s.Net_Salary
                   FROM Employee_Master e JOIN Employee_Salary_Details s
                   ON s.Employee_Id=e.Employee_Id AND s.Is_Active=1
                   WHERE e.Is_Deleted=0 AND e.Employee_Status='Active'"""
            ).fetchall()
            for employee in employees:
                db.execute(
                    """INSERT INTO Payroll_Master
                       (Employee_Id,Salary_Month,Basic_Salary,HRA,Allowances,Incentives,Bonus,
                        Deductions,Gross_Salary,Net_Salary,Status)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (employee["Employee_Id"], month, employee["Basic_Salary"], employee["HRA"],
                     employee["Allowances"], employee["Incentives"], 0, employee["Deductions"],
                     employee["Gross_Salary"], employee["Net_Salary"], "Calculated"),
                )
            db.execute("INSERT INTO Audit_Log(Entity_Name,Action,Details) VALUES (?,?,?)",
                       ("Payroll", "CALCULATE", f"Calculated payroll for {month}"))
            return len(employees)

    def set_status(self, payroll_id: int, status: str) -> None:
        allowed = {"Under Review": "Under Review", "Approved": "Approved", "Processed": "Processed"}
        if status not in allowed:
            raise PayrollException("Invalid payroll status.")
        with self.database.connect() as db:
            row = db.execute("SELECT Status FROM Payroll_Master WHERE Payroll_Id=?", (payroll_id,)).fetchone()
            if not row:
                raise PayrollException("Payroll record not found.")
            if row["Status"] == "Processed" and status != "Processed":
                raise PayrollException("Approved or processed payroll cannot be overwritten.")
            db.execute(
                "UPDATE Payroll_Master SET Status=?,Approved_By=?,Processed_On=CURRENT_TIMESTAMP WHERE Payroll_Id=?",
                (status, "admin" if status == "Approved" else None, payroll_id),
            )
