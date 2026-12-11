INSERT OR IGNORE INTO Role_Master(Role_Name) VALUES
('Super Admin'), ('HR Manager'), ('Payroll Manager'), ('Department Manager'), ('Employee'), ('Auditor');

INSERT OR IGNORE INTO Department_Master(Department_Code, Department_Name) VALUES
('ENG','Engineering'), ('SAL','Sales'), ('HR','Human Resources'), ('FIN','Finance'),
('OPS','Operations'), ('MKT','Marketing'), ('SUP','Support'), ('LEG','Legal'),
('PRO','Product'), ('ADM','Administration');

INSERT OR IGNORE INTO Designation_Master(Designation_Name) VALUES
('Software Engineer'), ('Senior Software Engineer'), ('Team Lead'), ('Manager'),
('Business Analyst'), ('Account Executive'), ('HR Executive'), ('Finance Analyst'),
('Operations Analyst'), ('Marketing Specialist'), ('Support Engineer'), ('Legal Advisor'),
('Product Manager'), ('Executive Assistant'), ('Data Analyst'), ('QA Engineer'),
('DevOps Engineer'), ('Architect'), ('Consultant'), ('Director');

INSERT OR IGNORE INTO Salary_Grade_Master(Grade_Code, Minimum_Salary, Maximum_Salary) VALUES
('A+',150000,NULL), ('A',100000,149999.99), ('B',75000,99999.99),
('C',45000,74999.99), ('D',25000,44999.99), ('E',0,24999.99);

INSERT OR IGNORE INTO Application_Settings(Setting_Key, Setting_Value) VALUES
('annual_ctc_multiplier','1.12'), ('deduction_percentage','0.10'), ('currency','INR'),
('payroll_day','28');
