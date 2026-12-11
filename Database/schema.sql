PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Role_Master (
  Role_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Role_Name TEXT NOT NULL UNIQUE,
  Is_Active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS User_Master (
  User_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Username TEXT NOT NULL UNIQUE,
  Password_Hash TEXT NOT NULL,
  Display_Name TEXT NOT NULL,
  Email TEXT NOT NULL UNIQUE,
  Is_Active INTEGER NOT NULL DEFAULT 1,
  Is_Deleted INTEGER NOT NULL DEFAULT 0,
  Created_On TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS User_Role_Mapping (
  User_Id INTEGER NOT NULL,
  Role_Id INTEGER NOT NULL,
  PRIMARY KEY (User_Id, Role_Id),
  FOREIGN KEY (User_Id) REFERENCES User_Master(User_Id),
  FOREIGN KEY (Role_Id) REFERENCES Role_Master(Role_Id)
);

CREATE TABLE IF NOT EXISTS Department_Master (
  Department_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Department_Code TEXT NOT NULL UNIQUE,
  Department_Name TEXT NOT NULL UNIQUE,
  Manager_User_Id INTEGER,
  Is_Active INTEGER NOT NULL DEFAULT 1,
  Is_Deleted INTEGER NOT NULL DEFAULT 0,
  Created_By TEXT DEFAULT 'system',
  Created_On TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  Modified_By TEXT,
  Modified_On TEXT,
  Deleted_By TEXT,
  Deleted_On TEXT,
  FOREIGN KEY (Manager_User_Id) REFERENCES User_Master(User_Id)
);

CREATE TABLE IF NOT EXISTS Designation_Master (
  Designation_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Designation_Name TEXT NOT NULL UNIQUE,
  Is_Active INTEGER NOT NULL DEFAULT 1,
  Is_Deleted INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS Salary_Grade_Master (
  Grade_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Grade_Code TEXT NOT NULL UNIQUE,
  Minimum_Salary REAL NOT NULL,
  Maximum_Salary REAL,
  Is_Active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS Employee_Master (
  Employee_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Employee_Code TEXT NOT NULL UNIQUE,
  First_Name TEXT NOT NULL,
  Last_Name TEXT NOT NULL,
  Email TEXT NOT NULL UNIQUE,
  Mobile_Number TEXT,
  Date_Of_Birth TEXT,
  Address TEXT,
  Department_Id INTEGER NOT NULL,
  Designation_Id INTEGER NOT NULL,
  Employment_Type TEXT NOT NULL DEFAULT 'Permanent',
  Reporting_Manager_Id INTEGER,
  Joining_Date TEXT NOT NULL,
  Work_Location TEXT,
  Employee_Status TEXT NOT NULL DEFAULT 'Active',
  Skills TEXT,
  Total_Experience REAL DEFAULT 0,
  Remarks TEXT,
  Is_Active INTEGER NOT NULL DEFAULT 1,
  Is_Deleted INTEGER NOT NULL DEFAULT 0,
  Created_By TEXT DEFAULT 'system',
  Created_On TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  Modified_By TEXT,
  Modified_On TEXT,
  Deleted_By TEXT,
  Deleted_On TEXT,
  FOREIGN KEY (Department_Id) REFERENCES Department_Master(Department_Id),
  FOREIGN KEY (Designation_Id) REFERENCES Designation_Master(Designation_Id),
  FOREIGN KEY (Reporting_Manager_Id) REFERENCES Employee_Master(Employee_Id)
);

CREATE TABLE IF NOT EXISTS Employee_Salary_Details (
  Salary_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Employee_Id INTEGER NOT NULL,
  Basic_Salary REAL NOT NULL,
  HRA REAL NOT NULL DEFAULT 0,
  Allowances REAL NOT NULL DEFAULT 0,
  Incentives REAL NOT NULL DEFAULT 0,
  Deductions REAL NOT NULL DEFAULT 0,
  Gross_Salary REAL NOT NULL,
  Net_Salary REAL NOT NULL,
  Annual_CTC REAL NOT NULL,
  Salary_Grade TEXT,
  Effective_From TEXT NOT NULL,
  Is_Active INTEGER NOT NULL DEFAULT 1,
  FOREIGN KEY (Employee_Id) REFERENCES Employee_Master(Employee_Id)
);

CREATE TABLE IF NOT EXISTS Employee_Performance (
  Performance_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Employee_Id INTEGER NOT NULL,
  Rating REAL NOT NULL,
  KPI_Score REAL NOT NULL,
  Review_Period TEXT NOT NULL,
  Reviewer_Comments TEXT,
  Review_Date TEXT NOT NULL,
  Approval_Status TEXT NOT NULL DEFAULT 'Draft',
  FOREIGN KEY (Employee_Id) REFERENCES Employee_Master(Employee_Id)
);

CREATE TABLE IF NOT EXISTS Payroll_Master (
  Payroll_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Employee_Id INTEGER NOT NULL,
  Salary_Month TEXT NOT NULL,
  Basic_Salary REAL NOT NULL,
  HRA REAL NOT NULL,
  Allowances REAL NOT NULL,
  Incentives REAL NOT NULL,
  Bonus REAL NOT NULL DEFAULT 0,
  Deductions REAL NOT NULL,
  Gross_Salary REAL NOT NULL,
  Net_Salary REAL NOT NULL,
  Status TEXT NOT NULL DEFAULT 'Draft',
  Processed_On TEXT,
  Approved_By TEXT,
  Created_On TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  Is_Deleted INTEGER NOT NULL DEFAULT 0,
  UNIQUE(Employee_Id, Salary_Month),
  FOREIGN KEY (Employee_Id) REFERENCES Employee_Master(Employee_Id)
);

CREATE TABLE IF NOT EXISTS Payroll_Transaction (
  Transaction_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Payroll_Id INTEGER NOT NULL,
  Transaction_Type TEXT NOT NULL,
  Amount REAL NOT NULL,
  Notes TEXT,
  Created_On TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (Payroll_Id) REFERENCES Payroll_Master(Payroll_Id)
);

CREATE TABLE IF NOT EXISTS Employee_Increment_History (
  Increment_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Employee_Id INTEGER NOT NULL,
  Previous_Salary REAL NOT NULL,
  Proposed_Salary REAL NOT NULL,
  Increment_Percentage REAL NOT NULL,
  Increment_Amount REAL NOT NULL,
  Effective_Date TEXT NOT NULL,
  Approval_Status TEXT NOT NULL DEFAULT 'Draft',
  FOREIGN KEY (Employee_Id) REFERENCES Employee_Master(Employee_Id)
);

CREATE TABLE IF NOT EXISTS Import_History (
  Import_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  File_Name TEXT NOT NULL,
  File_Type TEXT NOT NULL,
  Total_Rows INTEGER NOT NULL,
  Imported_Rows INTEGER NOT NULL,
  Rejected_Rows INTEGER NOT NULL,
  Imported_On TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  Status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS API_Integration_Log (
  Log_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  API_Name TEXT NOT NULL,
  HTTP_Method TEXT NOT NULL,
  Endpoint TEXT NOT NULL,
  Status_Code INTEGER,
  Execution_Time REAL,
  Request_Date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  Response_Status TEXT NOT NULL,
  Error_Message TEXT
);

CREATE TABLE IF NOT EXISTS Audit_Log (
  Audit_Id INTEGER PRIMARY KEY AUTOINCREMENT,
  Entity_Name TEXT NOT NULL,
  Entity_Id INTEGER,
  Action TEXT NOT NULL,
  User_Name TEXT,
  Details TEXT,
  Created_On TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Application_Settings (
  Setting_Key TEXT PRIMARY KEY,
  Setting_Value TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_employee_department ON Employee_Master(Department_Id);
CREATE INDEX IF NOT EXISTS idx_employee_status ON Employee_Master(Employee_Status);
CREATE INDEX IF NOT EXISTS idx_employee_deleted ON Employee_Master(Is_Deleted);
CREATE INDEX IF NOT EXISTS idx_payroll_month ON Payroll_Master(Salary_Month);
CREATE INDEX IF NOT EXISTS idx_payroll_employee ON Payroll_Master(Employee_Id);
