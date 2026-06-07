# =============================================================
# HR Attrition Analytics
# Dataset : hr_attrition_data.csv (1,470 employee records)
# Tools   : Python (Pandas, NumPy), SQL (MySQL-compatible queries)
# Author  : Manish Hunkeri
# =============================================================

import pandas as pd
import numpy as np

# ------------------------------------------------------------------
# STEP 1 — Load Data
# ------------------------------------------------------------------
df = pd.read_csv('hr_attrition_data.csv')
print("Shape:", df.shape)
print("\nFirst 5 rows:")
print(df.head())

# ------------------------------------------------------------------
# STEP 2 — Inspect Data Quality
# ------------------------------------------------------------------
print("\n--- Missing Values ---")
print(df.isnull().sum())

print("\n--- Data Types ---")
print(df.dtypes)

print("\n--- Basic Stats ---")
print(df.describe())

# ------------------------------------------------------------------
# STEP 3 — Data Cleaning (Pandas)
# ------------------------------------------------------------------

# 3a. Drop duplicates
before = len(df)
df.drop_duplicates(inplace=True)
print(f"\nDuplicates removed: {before - len(df)}")

# 3b. Fill missing values — none expected in this dataset
#     but handle defensively
df['MonthlyIncome'].fillna(df['MonthlyIncome'].median(), inplace=True)

# 3c. Correct data types
df['Attrition_Flag'] = (df['Attrition'] == 'Yes').astype(int)
df['OverTime_Flag']  = (df['OverTime'] == 'Yes').astype(int)

print("\nCleaning complete. Shape after cleaning:", df.shape)

# ------------------------------------------------------------------
# STEP 4 — Feature Engineering (NumPy)
# ------------------------------------------------------------------

# 4a. Income quartile bands
df['IncomeQuartile'] = pd.qcut(df['MonthlyIncome'], q=4,
                                labels=['Q1 (Low)','Q2','Q3','Q4 (High)'])

# 4b. Tenure band
df['TenureBand'] = pd.cut(df['YearsAtCompany'],
                           bins=[-1, 2, 5, 10, 100],
                           labels=['0-2 yrs','3-5 yrs','6-10 yrs','10+ yrs'])

# 4c. Attrition rate per group — using NumPy mean on flag
dept_attrition = df.groupby('Department')['Attrition_Flag'].agg(
    TotalEmployees='count',
    Attritions='sum'
)
dept_attrition['AttritionRate_%'] = np.round(
    dept_attrition['Attritions'] / dept_attrition['TotalEmployees'] * 100, 2
)
print("\n--- Attrition Rate by Department ---")
print(dept_attrition.sort_values('AttritionRate_%', ascending=False))

# 4d. Attrition by OverTime
ot_attrition = df.groupby('OverTime')['Attrition_Flag'].agg(
    Count='count', Attritions='sum'
)
ot_attrition['Rate_%'] = np.round(ot_attrition['Attritions'] / ot_attrition['Count'] * 100, 2)
print("\n--- Attrition by OverTime ---")
print(ot_attrition)

# 4e. Attrition by Income Quartile
income_attrition = df.groupby('IncomeQuartile', observed=True)['Attrition_Flag'].agg(
    Count='count', Attritions='sum'
)
income_attrition['Rate_%'] = np.round(
    income_attrition['Attritions'] / income_attrition['Count'] * 100, 2
)
print("\n--- Attrition by Income Quartile ---")
print(income_attrition)

# 4f. Attrition by Tenure Band
tenure_attrition = df.groupby('TenureBand', observed=True)['Attrition_Flag'].agg(
    Count='count', Attritions='sum'
)
tenure_attrition['Rate_%'] = np.round(
    tenure_attrition['Attritions'] / tenure_attrition['Count'] * 100, 2
)
print("\n--- Attrition by Tenure Band ---")
print(tenure_attrition)

# 4g. Job Role level attrition
role_attrition = df.groupby('JobRole')['Attrition_Flag'].agg(
    Count='count', Attritions='sum'
)
role_attrition['Rate_%'] = np.round(
    role_attrition['Attritions'] / role_attrition['Count'] * 100, 2
)
print("\n--- Attrition by Job Role (Top 5 Risk) ---")
print(role_attrition.sort_values('Rate_%', ascending=False).head(5))

# ------------------------------------------------------------------
# STEP 5 — SQL Queries (MySQL-compatible, run in MySQL Workbench)
# ------------------------------------------------------------------
sql_queries = """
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
"""

with open('sql_queries.sql', 'w') as f:
    f.write(sql_queries)
print("\nSQL queries saved to sql_queries.sql")

# ------------------------------------------------------------------
# STEP 6 — Export clean data for Power BI
# ------------------------------------------------------------------
df.to_csv('hr_attrition_clean.csv', index=False)
print("Clean dataset exported: hr_attrition_clean.csv")
print("\n=== Analysis Complete ===")
