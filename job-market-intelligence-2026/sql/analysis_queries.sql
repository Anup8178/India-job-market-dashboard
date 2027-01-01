-- DuckDB. Table `jobs` is the cleaned data registered by the Python script.

-- Q1 Total listings and Data Analyst count
SELECT COUNT(*) AS total_listings, COUNT(*) FILTER (WHERE is_da) AS data_analyst FROM jobs;

-- Q2 Top 10 locations
SELECT city, COUNT(*) AS listings FROM jobs WHERE is_da AND city <> 'Unknown'
GROUP BY city ORDER BY listings DESC, city LIMIT 10;

-- Q3 Salary disclosure rate and statistics
SELECT ROUND(100 * AVG(CASE WHEN salary_listed THEN 1 ELSE 0 END), 2) AS disclosure_pct,
       COUNT(salary_mid_lpa) AS valid_salary,
       ROUND(AVG(salary_min_lpa), 2) AS avg_min_lpa,
       ROUND(AVG(salary_max_lpa), 2) AS avg_max_lpa,
       ROUND(MEDIAN(salary_mid_lpa), 2) AS median_mid_lpa
FROM jobs WHERE is_da;

-- Q4 Listings by work mode
SELECT work_mode, COUNT(*) AS listings
FROM jobs WHERE is_da GROUP BY work_mode ORDER BY listings DESC;

-- Q5 Listings by experience level
SELECT experience_level, COUNT(*) AS listings,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct
FROM jobs WHERE is_da GROUP BY experience_level ORDER BY listings DESC;

-- Q6 Top 10 Data Analyst job titles
SELECT title, COUNT(*) AS listings FROM jobs WHERE is_da GROUP BY title ORDER BY listings DESC, title LIMIT 10;

-- Q7 SQL + Python vs Excel-only salary comparison
WITH grouped AS (
    SELECT salary_mid_lpa,
           CASE WHEN has_sql AND has_python THEN 'SQL + Python'
                WHEN has_excel AND NOT (has_sql OR has_python OR has_power_bi OR has_tableau) THEN 'Excel only'
           END AS skill_group
    FROM jobs WHERE is_da AND salary_mid_lpa IS NOT NULL
), stats AS (
    SELECT skill_group, COUNT(*) AS listings, MEDIAN(salary_mid_lpa) AS median_lpa
    FROM grouped WHERE skill_group IS NOT NULL GROUP BY skill_group
)
SELECT skill_group, listings, median_lpa,
       ROUND(100 * (median_lpa / MAX(median_lpa) FILTER (WHERE skill_group = 'Excel only') OVER () - 1), 1) AS premium_vs_excel_pct
FROM stats ORDER BY median_lpa DESC;

-- Q8 Top skills ranked within each city
WITH skills AS (
    SELECT city, 'SQL' AS skill FROM jobs WHERE is_da AND has_sql
    UNION ALL SELECT city, 'Excel' FROM jobs WHERE is_da AND has_excel
    UNION ALL SELECT city, 'Power BI' FROM jobs WHERE is_da AND has_power_bi
    UNION ALL SELECT city, 'Python' FROM jobs WHERE is_da AND has_python
    UNION ALL SELECT city, 'Tableau' FROM jobs WHERE is_da AND has_tableau
), top_cities AS (
    SELECT city FROM jobs WHERE is_da AND city <> 'Unknown' GROUP BY city ORDER BY COUNT(*) DESC LIMIT 5
), ranked AS (
    SELECT city, skill, COUNT(*) AS listings,
           RANK() OVER (PARTITION BY city ORDER BY COUNT(*) DESC) AS skill_rank
    FROM skills WHERE city IN (SELECT city FROM top_cities) GROUP BY city, skill
)
SELECT * FROM ranked WHERE skill_rank <= 3 ORDER BY city, skill_rank;
