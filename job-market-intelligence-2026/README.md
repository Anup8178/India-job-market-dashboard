# Job Market Intelligence 2026

A data analytics project on Data Analyst hiring in India. It analyzes 23,201 Naukri.com job listings, including 4,729 Data Analyst roles, to find which skills employers ask for, where they hire, what experience they want and what they pay.

**Tools:** Excel · Python (Pandas, Matplotlib) · SQL (DuckDB) · Power BI (dashboard in progress)

## Key Insights

- **SQL and Excel are the most requested tools**, appearing in 13.91% and 12.43% of Data Analyst postings.
- **SQL + Python postings list higher pay:** a median of 13.25 LPA, compared with 3.50 LPA for Excel-only postings. The sample is small (46 and 86 postings) and not adjusted for experience.
- **Mid-level roles (3–5 years) are the largest group** at 38.23%. Fresher roles are only 11.33%.
- **Only 11.14% of postings disclose a salary.** The median is 6.75 LPA.
- **Noida, Ahmedabad and Bangalore have the most postings.**

## How to Run It

You need Python 3 (tested with 3.12). Run these commands from the project folder.

1. Install the packages:
   ```
   python -m pip install -r requirements.txt
   ```
2. Download "Indian Tech Job Market 2026" from Kaggle and save the CSV as `data/jobs.csv`.
3. Run the analysis:
   ```
   python python/data_analyst_skills.py data/jobs.csv
   ```

The script cleans the data, runs the [8 SQL queries](sql/analysis_queries.sql), and saves charts and results in `outputs/`. It also creates two files in `data/` for Power BI.

If you see `Dataset not found`, check that the file isn't named `jobs.csv.csv`.

## Results

All results are for the 4,729 Data Analyst postings.

### Skills

| Skill | Listings | Share |
|-------|---------:|------:|
| SQL | 658 | 13.91% |
| Excel | 588 | 12.43% |
| Power BI | 505 | 10.68% |
| Python | 473 | 10.00% |
| Tableau | 175 | 3.70% |

### Top 10 locations

| Location | Listings | Fresher Share |
|----------|---------:|--------------:|
| Noida | 606 | 14.03% |
| Ahmedabad | 549 | 11.66% |
| Bangalore | 541 | 5.18% |
| Kolkata | 537 | 13.04% |
| Pune | 511 | 9.78% |
| Chennai | 495 | 13.54% |
| Mumbai | 479 | 11.27% |
| Gurgaon | 416 | 15.14% |
| Remote | 360 | 6.39% |
| Delhi | 164 | 14.63% |

### Experience

| Level | Listings | Share |
|-------|---------:|------:|
| Fresher | 536 | 11.33% |
| Junior (0–2 years) | 1,423 | 30.09% |
| Mid (3–5 years) | 1,808 | 38.23% |
| Senior (6–8 years) | 590 | 12.48% |
| Lead/Architect (9+ years) | 227 | 4.80% |
| Not stated | 145 | 3.07% |

Levels use the minimum experience asked for. A minimum of 0 years counts as Fresher.

### Salary

522 postings have a valid salary. The average range is 7.71 to 12.26 LPA.

![Salary tiers](outputs/charts/data_analyst_salary_tiers.png)

See [all query results](outputs/sql_results.md) and [all charts](outputs/charts).

## Data Cleaning

The dataset's ready-made salary and experience numbers contain errors, so the script reads the original text instead. The main corrections:

- **Unpaid roles** were stored as paying 10–18 LPA. They no longer count as a salary.
- **Monthly pay** was not converted to yearly. For example, 15,000/month is now 1.8 LPA, not 0.15.
- **Jobs asking for 10+ years** were stored as 0 years and labelled Fresher.

These corrections lowered the median salary from 9.50 to 6.75 LPA.

## Recommendations for Aspiring Data Analysts

1. **Start with SQL and Excel**, the two most requested tools.
2. **Then add Python and Power BI.** Each appears in about 10% of postings.
3. **Apply to junior roles too.** They outnumber fresher roles more than 2 to 1.
4. **Freshers: look beyond Bangalore.** Only 5.18% of its postings are for freshers, compared with 14.03% in Noida.

## Project Structure

```
├── data/       Dataset and cleaned files (CSVs not included)
├── notebooks/  Exploration notebook (to be added)
├── outputs/    Charts and query results
├── powerbi/    Dashboard build guide and measures
├── python/     Analysis script
└── sql/        SQL queries
```

## Dataset and Limitations

- **Source:** "Indian Tech Job Market 2026" on Kaggle, scraped from Naukri.com on June 10, 2025. License: CC BY-SA 4.0.
- Few postings show a salary, so treat the pay findings with caution.
- Skills are found by keyword, so the counts are approximate.
- Some postings are repeated, and the "Data Analyst" category includes related titles such as Business Analyst.

---

**Anup Mourya** · [LinkedIn](https://www.linkedin.com/in/anup1750/) · [GitHub](https://github.com/Anup8178)
