from Database.db_connection import DatabaseConnection


class DashboardRepository:
    def __init__(self, database: DatabaseConnection) -> None:
        self.database = database

    def summary(self) -> dict:
        with self.database.connect() as db:
            total = db.execute("SELECT COUNT(*) c FROM Employee_Master WHERE Is_Deleted=0").fetchone()["c"]
            active = db.execute("SELECT COUNT(*) c FROM Employee_Master WHERE Is_Deleted=0 AND Employee_Status='Active'").fetchone()["c"]
            departments = db.execute("SELECT COUNT(*) c FROM Department_Master WHERE Is_Deleted=0").fetchone()["c"]
            payroll = db.execute("SELECT COALESCE(SUM(Net_Salary),0) c FROM Payroll_Master").fetchone()["c"]
            average = db.execute("SELECT COALESCE(AVG(Gross_Salary),0) c FROM Employee_Salary_Details WHERE Is_Active=1").fetchone()["c"]
            ctc = db.execute("SELECT COALESCE(SUM(Annual_CTC),0) c FROM Employee_Salary_Details WHERE Is_Active=1").fetchone()["c"]
            pending = db.execute("SELECT COUNT(*) c FROM Payroll_Master WHERE Status IN ('Draft','Calculated','Under Review')").fetchone()["c"]
            performance = db.execute("SELECT COALESCE(AVG(Rating),0) c FROM Employee_Performance").fetchone()["c"]
            return {
                "total_employees": total,
                "active_employees": active,
                "inactive_employees": total-active,
                "departments": departments,
                "monthly_payroll": round(payroll, 2),
                "annual_ctc": round(ctc, 2),
                "average_salary": round(average, 2),
                "pending_approvals": pending,
                "new_employees": db.execute("SELECT COUNT(*) c FROM Employee_Master WHERE Joining_Date >= date('now','-30 days')").fetchone()["c"],
                "average_performance": round(performance, 2),
            }

    def analytics(self) -> dict:
        with self.database.connect() as db:
            department_rows = db.execute(
                """SELECT d.Department_Name name, COUNT(e.Employee_Id) value
                   FROM Department_Master d LEFT JOIN Employee_Master e
                   ON e.Department_Id=d.Department_Id AND e.Is_Deleted=0
                   GROUP BY d.Department_Id ORDER BY value DESC"""
            ).fetchall()
            grade_rows = db.execute(
                """SELECT Salary_Grade name, COUNT(*) value FROM Employee_Salary_Details
                   WHERE Is_Active=1 GROUP BY Salary_Grade ORDER BY Salary_Grade"""
            ).fetchall()
            payroll_rows = db.execute(
                """SELECT Salary_Month name, SUM(Net_Salary) value FROM Payroll_Master
                   GROUP BY Salary_Month ORDER BY Salary_Month"""
            ).fetchall()
            status_rows = db.execute(
                """SELECT Employee_Status name, COUNT(*) value FROM Employee_Master
                   WHERE Is_Deleted=0 GROUP BY Employee_Status"""
            ).fetchall()
            dept_salary = db.execute(
                """SELECT d.Department_Name name, SUM(s.Gross_Salary) value
                   FROM Department_Master d JOIN Employee_Master e ON e.Department_Id=d.Department_Id
                   JOIN Employee_Salary_Details s ON s.Employee_Id=e.Employee_Id AND s.Is_Active=1
                   WHERE e.Is_Deleted=0 GROUP BY d.Department_Id"""
            ).fetchall()
            performance_rows = db.execute(
                "SELECT Rating name, COUNT(*) value FROM Employee_Performance GROUP BY Rating"
            ).fetchall()
            increment_rows = db.execute(
                """SELECT Effective_Date name, AVG(Increment_Percentage) value
                   FROM Employee_Increment_History GROUP BY Effective_Date
                   ORDER BY Effective_Date LIMIT 12"""
            ).fetchall()
            joining_rows = db.execute(
                """SELECT substr(Joining_Date,1,7) name, COUNT(*) value
                   FROM Employee_Master WHERE Is_Deleted=0
                   GROUP BY substr(Joining_Date,1,7) ORDER BY name"""
            ).fetchall()
        def convert(rows):
            return [{"name": r["name"], "value": round(r["value"], 2)} for r in rows]
        return {
            "department_distribution": convert(department_rows),
            "salary_grades": convert(grade_rows),
            "monthly_payroll": convert(payroll_rows),
            "active_status": convert(status_rows),
            "department_salary": convert(dept_salary),
            "performance": convert(performance_rows),
            "increment_trend": convert(increment_rows),
            "joining_trend": convert(joining_rows),
        }
