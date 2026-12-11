from pathlib import Path

from Database.db_connection import DatabaseConnection
from app.config import settings, BASE_DIR


def initialize_database(database_path: Path | None = None) -> None:
    database = DatabaseConnection(database_path)
    with database.connect() as connection:
        connection.executescript((BASE_DIR / "Database/schema.sql").read_text(encoding="utf-8"))
        connection.executescript((BASE_DIR / "Database/seed_data.sql").read_text(encoding="utf-8"))
        ensure_demo_data(connection)


def ensure_demo_data(connection) -> None:
    from app.core.security import hash_password

    if connection.execute("SELECT COUNT(*) FROM User_Master").fetchone()[0] == 0:
        password_hash = hash_password("Admin@123")
        cursor = connection.execute(
            "INSERT INTO User_Master(Username,Password_Hash,Display_Name,Email) VALUES (?,?,?,?)",
            ("admin", password_hash, "WorkForce Administrator", "admin@workforcepro.local"),
        )
        role_id = connection.execute(
            "SELECT Role_Id FROM Role_Master WHERE Role_Name='Super Admin'"
        ).fetchone()[0]
        connection.execute(
            "INSERT INTO User_Role_Mapping(User_Id,Role_Id) VALUES (?,?)",
            (cursor.lastrowid, role_id),
        )

    if connection.execute("SELECT COUNT(*) FROM Employee_Master").fetchone()[0] == 0:
        connection.executescript("""
        WITH RECURSIVE seq(n) AS (
          VALUES(1) UNION ALL SELECT n+1 FROM seq WHERE n<200
        )
        INSERT INTO Employee_Master
          (Employee_Code,First_Name,Last_Name,Email,Mobile_Number,Department_Id,Designation_Id,
           Employment_Type,Joining_Date,Work_Location,Employee_Status,Skills,Total_Experience)
        SELECT 'EMP'||printf('%04d',n),
               'Employee'||n,'Demo',
               'employee'||n||'@workforcepro.local',
               '900000'||printf('%04d',n),
               ((n-1)%10)+1, ((n-1)%20)+1,
               CASE WHEN n%7=0 THEN 'Contract' ELSE 'Permanent' END,
               date('2024-01-01','+'||(n%700)||' days'),
               CASE n%4 WHEN 0 THEN 'Pune' WHEN 1 THEN 'Mumbai' WHEN 2 THEN 'Bengaluru' ELSE 'Remote' END,
               CASE WHEN n%10=0 THEN 'Inactive' ELSE 'Active' END,
               CASE n%5 WHEN 0 THEN 'Python,SQL,Analytics' WHEN 1 THEN 'Leadership,Strategy' WHEN 2 THEN 'HR,Recruitment' WHEN 3 THEN 'Finance,Excel' ELSE 'Operations,Support' END,
               (n%15)+1
        FROM seq;

        INSERT INTO Employee_Salary_Details
          (Employee_Id,Basic_Salary,HRA,Allowances,Incentives,Deductions,Gross_Salary,Net_Salary,Annual_CTC,Salary_Grade,Effective_From)
        SELECT Employee_Id,
               18000+(Employee_Id%55)*2000,
               5000+(Employee_Id%18)*300,
               3000+(Employee_Id%12)*250,
               1000+(Employee_Id%8)*300,
               2500+(Employee_Id%10)*150,
               27500+(Employee_Id%55)*2000,
               25000+(Employee_Id%55)*1800,
               380000+(Employee_Id%55)*27000,
               CASE WHEN Employee_Id%55>=50 THEN 'A+' WHEN Employee_Id%55>=40 THEN 'A'
                    WHEN Employee_Id%55>=28 THEN 'B' WHEN Employee_Id%55>=15 THEN 'C'
                    WHEN Employee_Id%55>=5 THEN 'D' ELSE 'E' END,
               Joining_Date
        FROM Employee_Master;
        """)

        connection.executescript("""
        WITH RECURSIVE months(m) AS (
          VALUES(1) UNION ALL SELECT m+1 FROM months WHERE m<12
        )
        INSERT INTO Payroll_Master
          (Employee_Id,Salary_Month,Basic_Salary,HRA,Allowances,Incentives,Bonus,Deductions,Gross_Salary,Net_Salary,Status,Approved_By)
        SELECT e.Employee_Id,
               '2025-'||printf('%02d',m)||'-01',
               s.Basic_Salary,s.HRA,s.Allowances,s.Incentives,
               CASE WHEN m=3 OR m=9 THEN s.Basic_Salary*0.10 ELSE 0 END,
               s.Deductions,s.Gross_Salary,s.Net_Salary,
               CASE WHEN m=12 THEN 'Processed' ELSE 'Approved' END,'admin'
        FROM Employee_Master e
        JOIN Employee_Salary_Details s ON s.Employee_Id=e.Employee_Id
        CROSS JOIN months;

        WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM seq WHERE n<200)
        INSERT INTO Employee_Performance(Employee_Id,Rating,KPI_Score,Review_Period,Reviewer_Comments,Review_Date,Approval_Status)
        SELECT n,
               2.5+(n%5)*0.5,
               65+(n%36),
               'H1 2025',
               'Demonstrates consistent professional performance.',
               '2025-06-30','Approved';

        WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM seq WHERE n<100)
        INSERT INTO Employee_Increment_History
          (Employee_Id,Previous_Salary,Proposed_Salary,Increment_Percentage,Increment_Amount,Effective_Date,Approval_Status)
        SELECT n,
               50000+(n%40)*1000,
               55000+(n%40)*1100,
               8+(n%5),
               5000+(n%40)*100,
               '2025-04-01','Approved';

        INSERT INTO Audit_Log(Entity_Name,Entity_Id,Action,User_Name,Details)
        VALUES ('System',NULL,'INITIALIZED','system','Demo database initialized with 200 employees');
        """)
