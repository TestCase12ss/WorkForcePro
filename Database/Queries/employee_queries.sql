SELECT e.*, d.Department_Name, g.Designation_Name
FROM Employee_Master e
JOIN Department_Master d ON d.Department_Id=e.Department_Id
JOIN Designation_Master g ON g.Designation_Id=e.Designation_Id
WHERE e.Is_Deleted=0;
