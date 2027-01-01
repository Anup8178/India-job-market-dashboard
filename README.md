# Power BI dashboard: build guide

Run the Python script first. It creates both files used here.

## 1. Load the data
1. **Get data > Text/CSV >** `data/jobs_clean.csv` **> Transform Data**. Name the query `jobs`.
2. In Power Query, use **New Source > Text/CSV** to add `data/job_skills.csv`. Name it `job_skills`.
3. In `jobs`, check that the salary columns (`salary_min_lpa`, `salary_max_lpa`, `salary_mid_lpa`) are Decimal Number and that `is_da` is True/False. Power BI usually sets these correctly.
4. In `job_skills`, if the headers show as `Column1` and `Column2`, click **Use First Row as Headers**.
5. Click **Close & Apply**.

## 2. Connect and sort
1. In **Model view**, drag `jobs[job_id]` onto `job_skills[job_id]`. If Power BI already made the link, double-click it instead. Set it to one-to-many from `jobs`, with cross-filter direction **Both**.
2. In **Table view**, select `experience_level`, then **Column tools > Sort by column > experience_order**.
3. Do the same for `salary_tier` with `salary_tier_order`.

## 3. Add the measures
1. Open **DAX query view**, paste all of `measures.dax`, and click **Run**.
2. Compare the result with the check table below, then click **Update model with changes**.
3. Select each measure ending in `%` and set its format to **Percentage** with 2 decimals.

If you don't have DAX query view, use **New measure** and add them one at a time as `Name = formula`, without `MEASURE jobs[...]`.

## 4. Build the pages
On every page except Overview, drag `is_da` to **Filters on this page** and select **True**.

| Page | Visual | Fields |
|------|--------|--------|
| **Overview** | 5 cards | `Total Postings`, `DA Postings`, `DA Share %`, `Salary Disclosure %`, `Median Salary LPA` |
| **Skills** | Bar chart | `job_skills[skill]` by `Skill Share %` |
| | Column chart | `skill_group` by `Median Salary LPA`, with `Valid Salary Postings` as a tooltip. Filter out "Other" |
| **Locations** | Bar chart | `city` by `DA Postings`, Top N filter = 10 |
| | Bar chart | `city` by `Fresher Share %`, Top N filter = 10 by `DA Postings` |
| | Donut chart | `work_mode` by `DA Postings` |
| **Salary & Experience** | Column chart | `experience_level` by `DA Postings` |
| | Column chart | `salary_tier` by `Valid Salary Postings`. Filter out (Blank) |

Sort the experience and salary tier charts by their category, ascending.

Add slicers for `city`, `experience_level`, `job_skills[skill]` and `work_mode`. Copy them to the other pages and choose **Sync** when asked.

Add a note beside the skill pay chart: "Based on 46 and 86 postings; not adjusted for experience."

## 5. Check the numbers
With no slicer selected:

| Item | Expected |
|------|---------:|
| Total postings | 23,201 |
| Data Analyst postings | 4,729 |
| Data Analyst share | 20.38% |
| Salary disclosure | 11.14% |
| Valid salary postings | 522 |
| Median salary | 6.75 LPA |
| Fresher share | 11.33% |
| SQL postings | 658 (13.91%) |
| SQL + Python vs Excel only | 13.25 vs 3.50 LPA |
| Noida | 606 |
| On-site / Remote / Hybrid | 4,065 / 381 / 283 |

## 📊 Dashboard Preview
### 1. Job Market Overview
![Job Market Overview](./outputs/dashboard/job_market_overview.webp)

### 2. Salary Analysis
![Salary Analysis](./outputs/dashboard/salary_analysis.webp)

### 3. Skills Analysis
![Skills Analysis](./outputs/dashboard/skills_analysis.webp)

### Dashboard Highlights
- **5K** Data Analyst Job Postings
- **9.98 LPA** Average Salary
- **6.75 LPA** Median Salary
- **11.14%** Salary Disclosure Rate
- City-wise Data Analyst Job Distribution
- Salary Comparison by Experience Level
- Skill Demand Analysis (Power BI, Excel, SQL, Tableau & Python)
The dashboard provides an interactive overview of India's Data Analyst job market, highlighting job trends, salary insights, and in-demand technical skills.
## 6. Save
1. Save the report as `powerbi/job_market_intelligence.pbix`.
2. Save a screenshot as `outputs/dashboard/dashboard_overview.png`.
3. Update the dashboard section of the main README.
