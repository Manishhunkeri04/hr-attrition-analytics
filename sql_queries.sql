
-- ============================================================
-- HR Attrition Analytics — SQL Queries
-- Run these in MySQL Workbench after importing the CSV
-- ============================================================

-- Q1: Overall attrition rate
SELECT
    COUNT(*) AS TotalEmployees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS TotalAttritions,
    ROUND(SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS AttritionRate_Pct
FROM hr_attrition;

-- Q2: Attrition rate by department (window function)
SELECT
    Department,
    COUNT(*) AS TotalEmployees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Attritions,
    ROUND(SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS AttritionRate_Pct,
    RANK() OVER (ORDER BY SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) DESC) AS RiskRank
FROM hr_attrition
GROUP BY Department;

-- Q3: Attrition by overtime and income quartile
SELECT
    OverTime,
    NTILE(4) OVER (ORDER BY MonthlyIncome) AS IncomeQuartile,
    COUNT(*) AS Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Attritions,
    ROUND(SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS Rate_Pct
FROM hr_attrition
GROUP BY OverTime, NTILE(4) OVER (ORDER BY MonthlyIncome)
ORDER BY Rate_Pct DESC;

-- Q4: Top 5 high-risk job roles
SELECT
    JobRole,
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Attritions,
    ROUND(SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS AttritionRate_Pct
FROM hr_attrition
GROUP BY JobRole
ORDER BY AttritionRate_Pct DESC
LIMIT 5;

-- Q5: Employees with high attrition risk profile
SELECT
    EmployeeID,
    Department,
    JobRole,
    MonthlyIncome,
    YearsAtCompany,
    OverTime,
    JobSatisfaction,
    Attrition
FROM hr_attrition
WHERE OverTime = 'Yes'
  AND JobSatisfaction <= 2
  AND MonthlyIncome < 5000
ORDER BY MonthlyIncome ASC;
