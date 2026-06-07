# HR Attrition Analytics

## Business Problem
An organisation was experiencing rising employee resignation rates but had no structured way to identify which departments, salary bands, or job roles carried the highest attrition risk. The goal was to analyse existing HR data, surface high-risk segments, and provide actionable retention recommendations.

## Tools Used
- **Python** (Pandas, NumPy) — data cleaning, feature engineering, RFM-style scoring
- **SQL** (MySQL) — window functions, cohort aggregations, risk ranking
- **Power BI + DAX** — interactive dashboard with KPIs

## Dataset
- Source: IBM HR Analytics (structured sample, 1,470 employee records)
- Fields: Department, Job Role, Monthly Income, Overtime, Years at Company, Job Satisfaction, Attrition

## What I Did

### 1. Data Cleaning (Pandas)
- Removed duplicate records
- Filled missing income values with median
- Encoded `Attrition` and `OverTime` as binary flags for analysis

### 2. Feature Engineering (NumPy)
- Created income quartile bands using `pd.qcut`
- Created tenure bands (0-2 yrs, 3-5 yrs, 6-10 yrs, 10+)
- Calculated attrition rates per group using NumPy mean aggregations

### 3. SQL Analysis
- Used `RANK()` window function to rank departments by attrition rate
- Used `NTILE(4)` to segment employees by income quartile
- Identified high-risk profiles: overtime + low satisfaction + low income

### 4. Key Findings
- **Sales department** had the highest attrition rate (~26%)
- Employees working **overtime** had 2.3x higher attrition than non-overtime staff
- **Q1 income earners** (lowest quartile) had attrition rate of ~32%
- Employees with **0-2 years tenure** accounted for 40%+ of all attrition

## Files
| File | Description |
|------|-------------|
| `hr_attrition_data.csv` | Raw dataset |
| `hr_attrition_analysis.py` | Full Python analysis script |
| `sql_queries.sql` | MySQL queries used for analysis |
| `hr_attrition_clean.csv` | Cleaned dataset (Power BI input) |

## How to Run
```bash
pip install pandas numpy
python hr_attrition_analysis.py
```
SQL queries can be run in MySQL Workbench after importing `hr_attrition_clean.csv`.
