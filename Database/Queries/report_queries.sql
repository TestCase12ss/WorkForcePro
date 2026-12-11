SELECT d.Department_Name, COUNT(e.Employee_Id) Employee_Count
FROM Department_Master d
LEFT JOIN Employee_Master e ON e.Department_Id=d.Department_Id AND e.Is_Deleted=0
GROUP BY d.Department_Id;
