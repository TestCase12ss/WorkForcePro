from fastapi import FastAPI, Request, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from pathlib import Path
from io import StringIO, BytesIO
import csv
import jwt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side

from Database.db_connection import DatabaseConnection
from Database.db_initializer import initialize_database
from app.config import BASE_DIR
from app.core.security import verify_password, create_access_token, decode_access_token
from app.repositories.dashboard_repository import DashboardRepository
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.payroll_repository import PayrollRepository
from app.services.employee_service import EmployeeService
from app.schemas.employee_schemas import EmployeeInput
from app.exceptions.exceptions import WorkForceException
from app.models.salary_calculator import SalaryCalculator

initialize_database()

app = FastAPI(title="WorkForce Pro", version="1.0.0",
              description="Enterprise Workforce & Payroll Analytics Management System")
app.add_middleware(CORSMiddleware,
                   allow_origins=["*"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

app.mount("/static", StaticFiles(directory=BASE_DIR/"app/static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR/"app/templates"))
database = DatabaseConnection()
security = HTTPBearer(auto_error=False)


class LoginRequest(BaseModel):
    username: str
    password: str


class PayrollAction(BaseModel):
    salary_month: str


class PayrollStatus(BaseModel):
    payroll_id: int
    status: str


def success(message: str, data=None):
    return {"success": True, "message": message, "data": data, "errors": []}


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(security)):
    if not credentials:
        raise HTTPException(status_code=401, detail="Authentication required.")
    try:
        payload = decode_access_token(credentials.credentials)
        return payload
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")


@app.exception_handler(WorkForceException)
async def workforce_exception_handler(request: Request, exc: WorkForceException):
    return JSONResponse(status_code=exc.status_code,
                        content={"success": False, "message": str(exc), "data": None,
                                 "errors": [str(exc)]})


@app.get("/", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/auth/login")
async def login(payload: LoginRequest):
    with database.connect() as db:
        user = db.execute(
            "SELECT * FROM User_Master WHERE Username=? AND Is_Deleted=0 AND Is_Active=1",
            (payload.username,),
        ).fetchone()
        if not user or not verify_password(payload.password, user["Password_Hash"]):
            return JSONResponse(status_code=401,
                                content={"success": False, "message": "Invalid username or password.",
                                         "data": None, "errors": ["Unauthorized"]})
        roles = [row["Role_Name"] for row in db.execute(
            """SELECT r.Role_Name FROM Role_Master r JOIN User_Role_Mapping m ON m.Role_Id=r.Role_Id
               WHERE m.User_Id=?""", (user["User_Id"],))]
    token = create_access_token(user["Username"], roles)
    return success("Login successful.", {"access_token": token, "token_type": "bearer",
                                         "display_name": user["Display_Name"], "roles": roles})


@app.get("/api/dashboard/summary")
async def dashboard_summary(user=Depends(current_user)):
    return success("Dashboard summary loaded.", DashboardRepository(database).summary())


@app.get("/api/dashboard/analytics")
async def dashboard_analytics(user=Depends(current_user)):
    return success("Dashboard analytics loaded.", DashboardRepository(database).analytics())


@app.get("/api/employees")
async def list_employees(search: str = "", department_id: int | None = None,
                         status: str = "", page: int = 1, page_size: int = 25,
                         user=Depends(current_user)):
    data = EmployeeService(database).list_employees(search, department_id, status, page, page_size)
    return success("Employees loaded.", data)


@app.get("/api/employees/{employee_id}")
async def get_employee(employee_id: int, user=Depends(current_user)):
    return success("Employee loaded.", EmployeeService(database).get_employee(employee_id))


@app.post("/api/employees")
async def create_employee(payload: EmployeeInput, user=Depends(current_user)):
    employee_id = EmployeeService(database).save_employee(payload.model_dump())
    return success("Employee saved successfully.", {"employee_id": employee_id})


@app.put("/api/employees/{employee_id}")
async def update_employee(employee_id: int, payload: EmployeeInput, user=Depends(current_user)):
    EmployeeService(database).save_employee(payload.model_dump(), employee_id)
    return success("Employee updated successfully.", {"employee_id": employee_id})


@app.delete("/api/employees/{employee_id}")
async def delete_employee(employee_id: int, user=Depends(current_user)):
    EmployeeService(database).delete_employee(employee_id)
    return success("Employee deleted successfully.", {"employee_id": employee_id})


@app.post("/api/employees/{employee_id}/restore")
async def restore_employee(employee_id: int, user=Depends(current_user)):
    EmployeeService(database).restore_employee(employee_id)
    return success("Employee restored successfully.", {"employee_id": employee_id})


@app.post("/api/employees/{employee_id}/activate")
async def activate_employee(employee_id: int, active: bool = True, user=Depends(current_user)):
    EmployeeService(database).set_status(employee_id, active)
    return success("Employee status updated.", {"employee_id": employee_id, "active": active})


@app.get("/api/departments")
async def departments(user=Depends(current_user)):
    with database.connect() as db:
        rows = db.execute("SELECT * FROM Department_Master WHERE Is_Deleted=0 ORDER BY Department_Name").fetchall()
        designations = db.execute("SELECT * FROM Designation_Master WHERE Is_Deleted=0 ORDER BY Designation_Name").fetchall()
    return success("Departments loaded.", {
        "departments": [dict(row) for row in rows],
        "designations": [dict(row) for row in designations],
    })


@app.get("/api/payroll")
async def payroll(month: str = "", status: str = "", page: int = 1,
                  user=Depends(current_user)):
    limit = 100
    rows, total = PayrollRepository(database).list_payroll(month, status, limit, (page-1)*limit)
    return success("Payroll loaded.", {"items": rows, "total": total, "page": page})


@app.post("/api/payroll/calculate")
async def calculate_payroll(payload: PayrollAction, user=Depends(current_user)):
    count = PayrollRepository(database).calculate_month(payload.salary_month)
    return success("Payroll calculated successfully.", {"processed_employees": count,
                                                       "salary_month": payload.salary_month})


@app.post("/api/payroll/process")
async def process_payroll(payload: PayrollStatus, user=Depends(current_user)):
    PayrollRepository(database).set_status(payload.payroll_id, payload.status)
    return success("Payroll status updated.", {"payroll_id": payload.payroll_id,
                                                "status": payload.status})


@app.post("/api/import/employees")
async def import_employees(file: UploadFile = File(...), user=Depends(current_user)):
    if file.content_type not in ("text/csv", "application/json", "application/octet-stream"):
        raise HTTPException(status_code=400, detail="Upload a CSV or JSON file.")
    content = (await file.read()).decode("utf-8-sig")
    if len(content) > 5_000_000:
        raise HTTPException(status_code=413, detail="File exceeds 5 MB.")
    imported = rejected = 0
    records = []
    if file.filename.lower().endswith(".json"):
        import json
        records = json.loads(content)
    else:
        records = list(csv.DictReader(StringIO(content)))
    for record in records:
        try:
            department_name = record.get("Department_Name") or record.get("department_name")
            designation_name = record.get("Designation_Name") or record.get("designation_name")
            with database.connect() as db:
                department = db.execute("SELECT Department_Id FROM Department_Master WHERE Department_Name=?", (department_name,)).fetchone()
                designation = db.execute("SELECT Designation_Id FROM Designation_Master WHERE Designation_Name=?", (designation_name,)).fetchone()
            if not department or not designation:
                rejected += 1
                continue
            payload = {
                "employee_code": record.get("Employee_Code") or record.get("employee_code"),
                "first_name": record.get("First_Name") or record.get("first_name"),
                "last_name": record.get("Last_Name") or record.get("last_name"),
                "email": record.get("Email") or record.get("email"),
                "mobile_number": record.get("Mobile_Number") or record.get("mobile_number"),
                "department_id": department["Department_Id"],
                "designation_id": designation["Designation_Id"],
                "employment_type": record.get("Employment_Type") or "Permanent",
                "joining_date": record.get("Joining_Date") or "2026-01-01",
                "basic_salary": float(record.get("Basic_Salary") or record.get("basic_salary") or 50000),
                "hra": float(record.get("HRA") or record.get("hra") or 0),
                "allowances": float(record.get("Allowances") or record.get("allowances") or 0),
                "incentives": float(record.get("Incentives") or record.get("incentives") or 0),
                "deductions": float(record.get("Deductions") or record.get("deductions") or 0),
            }
            EmployeeService(database).save_employee(payload)
            imported += 1
        except Exception:
            rejected += 1
    with database.connect() as db:
        db.execute("INSERT INTO Import_History(File_Name,File_Type,Total_Rows,Imported_Rows,Rejected_Rows,Status) VALUES (?,?,?,?,?,?)",
                   (file.filename, file.filename.rsplit(".",1)[-1], len(records), imported, rejected, "Completed"))
    return success("Import completed.", {"total": len(records), "imported": imported, "rejected": rejected})


@app.get("/api/reports/employees")
async def employee_report(user=Depends(current_user)):
    rows, _ = EmployeeRepository(database).search("", None, "", 0, 1000)
    return success("Employee report loaded.", rows)


@app.get("/api/reports/payroll")
async def payroll_report(user=Depends(current_user)):
    rows, total = PayrollRepository(database).list_payroll("", "", 1000, 0)
    return success("Payroll report loaded.", {"items": rows, "total": total})


@app.get("/api/reports/increments")
async def increment_report(user=Depends(current_user)):
    with database.connect() as db:
        rows = db.execute(
            """SELECT i.*,e.Employee_Code,e.First_Name,e.Last_Name,d.Department_Name
               FROM Employee_Increment_History i
               JOIN Employee_Master e ON e.Employee_Id=i.Employee_Id
               JOIN Department_Master d ON d.Department_Id=e.Department_Id
               ORDER BY i.Effective_Date DESC"""
        ).fetchall()
    return success("Increment report loaded.", [dict(row) for row in rows])


@app.get("/api/audit-logs")
async def audit_logs(user=Depends(current_user)):
    with database.connect() as db:
        rows = db.execute("SELECT * FROM Audit_Log ORDER BY Audit_Id DESC LIMIT 200").fetchall()
    return success("Audit logs loaded.", [dict(row) for row in rows])


@app.get("/api/export/employees")
async def export_employees(format: str = "csv", user=Depends(current_user)):
    rows, _ = EmployeeRepository(database).search("", None, "", 0, 1000)
    if format == "json":
        content = __import__("json").dumps(rows, default=str)
        return StreamingResponse(iter([content]), media_type="application/json",
                                 headers={"Content-Disposition": "attachment; filename=employees.json"})
    if format == "xlsx":
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Employees"
        headers = ["Employee Code","Name","Department","Designation","Employment Type","Joining Date","Gross Salary","Annual CTC","Grade","Status"]
        sheet.append(headers)
        for row in rows:
            sheet.append([row["Employee_Code"], f"{row['First_Name']} {row['Last_Name']}",
                          row["Department_Name"], row["Designation_Name"], row["Employment_Type"],
                          row["Joining_Date"], row["Gross_Salary"], row["Annual_CTC"],
                          row["Salary_Grade"], row["Employee_Status"]])
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="2563EB")
        for column in sheet.columns:
            width = min(24, max(len(str(cell.value or "")) + 2 for cell in column))
            sheet.column_dimensions[column[0].column_letter].width = width
        summary = workbook.create_sheet("Summary")
        summary.append(["Metric","Value"])
        summary.append(["Total Employees", len(rows)])
        summary.append(["Active Employees", sum(1 for r in rows if r["Employee_Status"]=="Active")])
        output = BytesIO()
        workbook.save(output)
        output.seek(0)
        return StreamingResponse(output, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                 headers={"Content-Disposition": "attachment; filename=employees.xlsx"})
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=["Employee_Code","First_Name","Last_Name","Email",
                                                "Department_Name","Designation_Name","Employment_Type",
                                                "Joining_Date","Gross_Salary","Annual_CTC","Salary_Grade","Employee_Status"])
    writer.writeheader()
    for row in rows:
        safe = {key: str(row.get(key, "")).replace("=", "'=").replace("+","'+").replace("-","'-").replace("@","'@")
                if key in ("Employee_Code","First_Name","Last_Name","Email") else row.get(key, "")
                for key in writer.fieldnames}
        writer.writerow(safe)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=employees.csv"})
