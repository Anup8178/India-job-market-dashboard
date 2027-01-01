"""Clean the job listings, analyse Data Analyst roles, run SQL, save charts and tables.
Run from the project root:  python python/data_analyst_skills.py data/jobs.csv
"""
import re
import sys
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"

# If auto-detection picks the wrong column, set its exact name here.
OVERRIDE = {"title": None, "category": None, "location": None, "skills": None,
            "description": None, "salary": None, "salary_min": None,
            "salary_max": None, "experience": None, "exp_min": None, "work_mode": None}
CANDIDATES = {
    "title": ["job_title", "title", "designation"],
    "category": ["role_category", "job_category", "category", "search_keyword"],
    "location": ["primary_city", "location", "locations", "city"],
    "skills": ["skills_required", "skills", "key_skills", "tags", "tags_and_skills"],
    "description": ["job_description", "description"],
    "salary": ["salary_raw", "salary", "salary_range", "salary_text"],
    "salary_min": ["salary_min_lpa", "salary_min", "min_salary", "minimum_salary"],
    "salary_max": ["salary_max_lpa", "salary_max", "max_salary", "maximum_salary"],
    "experience": ["experience_raw", "experience", "experience_required", "experience_text"],
    "exp_min": ["experience_min_yrs", "experience_min", "min_experience", "minimum_experience"],
    "work_mode": ["work_mode", "workplace_type"],
}
MAX_LPA = 200  # higher values are treated as typing errors (one listing says "9.5 Cr and above")
SKILLS = {
    "SQL": r"\b(?:sql|mysql|postgresql|postgres|ms sql|sql server|pl/sql)\b",
    "Excel": r"\b(?:excel|vlookup|pivot tables?)\b(?!\s+(?:in|at)\b)",
    "Power BI": r"\b(?:power\s?bi|dax)\b",
    "Python": r"\b(?:python|pandas|numpy)\b",
    "Tableau": r"\btableau\b",
}
CITY_ALIASES = {"bengaluru": "Bangalore", "gurugram": "Gurgaon", "new delhi": "Delhi", "bombay": "Mumbai"}
LEVELS = ["Fresher", "Junior (0-2 years)", "Mid (3-5 years)", "Senior (6-8 years)", "Lead/Architect (9+ years)", "Not stated"]
TIERS = ["Entry (<3 LPA)", "Junior (3-6 LPA)", "Mid (6-10 LPA)", "Senior (10-20 LPA)", "Leadership (20+ LPA)"]


def find_columns(df):
    lookup = {re.sub(r"\W+", "_", c.strip().lower()): c for c in df.columns}
    return {k: OVERRIDE[k] or next((lookup[n] for n in names if n in lookup), None)
            for k, names in CANDIDATES.items()}


def col(df, name):
    return df[name].fillna("").astype(str) if name else pd.Series("", index=df.index)


def to_lpa(x):
    return x / 100000 if pd.notna(x) and x >= 1000 else x


def parse_salary(text):
    """Return (min, max) in lakhs per year from text such as '50,000-3 Lacs PA' or '15,000/month'."""
    t = re.sub(r"\(.*?\)", "", text.lower()).replace(",", "")
    parts = re.findall(r"(\d+(?:\.\d+)?)\s*(lac|lakh|cr)?", t)[:2]
    if not parts:  # "Not disclosed", "Unpaid"
        return (None, None)
    values = []
    for number, unit in parts:
        value = float(number)
        if value >= 1000:  # plain rupees, e.g. 50,000
            value = value / 100000
        elif (unit or parts[-1][1]) == "cr":
            value = value * 100
        values.append(value * 12 if "month" in t else value)
    return (values[0], values[-1])


def parse_experience(text):
    """Return minimum years. Internship durations and dates ('6 months duration', '1 Jun') are not experience."""
    t = text.lower()
    if "fresher" in t:
        return 0.0
    m = re.match(r"\s*(\d+)\s*(?:-\s*\d+)?\s*\+?\s*(?:yrs?|years?)\b", t)
    return float(m.group(1)) if m else None


def city(text):
    low = text.lower()
    if "remote" in low:
        return "Remote"
    first = re.split(r"[,/|;]", re.sub(r"hybrid\s*-\s*", "", low))[0]
    first = re.sub(r"\(.*?\)", "", first).strip(" []'\"")
    return CITY_ALIASES.get(first, first.title()) or "Unknown"


def level(years):
    if pd.isna(years):
        return LEVELS[5]
    if years < 1:
        return LEVELS[0]
    return LEVELS[1] if years < 3 else LEVELS[2] if years < 6 else LEVELS[3] if years < 9 else LEVELS[4]


def tier(mid):
    if pd.isna(mid):
        return None
    return TIERS[0] if mid < 3 else TIERS[1] if mid < 6 else TIERS[2] if mid < 10 else TIERS[3] if mid < 20 else TIERS[4]


def clean(raw):
    c = find_columns(raw)
    print("Columns used:", c)
    if not c["title"] or not (c["skills"] or c["description"]):
        sys.exit(f"Set OVERRIDE. Columns in your file: {list(raw.columns)}")
    df = pd.DataFrame({"title": col(raw, c["title"]).str.strip()})
    cat = col(raw, c["category"]).str.lower()
    df["is_da"] = (cat.str.contains("data.?analy") if cat.str.contains("data.?analy").any()
                   else df["title"].str.lower().str.contains("data analyst"))
    df["city"] = col(raw, c["location"]).map(city)
    df["work_mode"] = (col(raw, c["work_mode"]).str.strip().replace("", "Not stated") if c["work_mode"]
                       else df["city"].map(lambda x: "Remote" if x == "Remote" else "On-site/Hybrid"))

    # Prefer the original text: the dataset's pre-parsed numbers contain errors
    # (unpaid roles stored as 10-18 LPA, monthly pay not annualised, "10-15 Yrs" stored as 0).
    if c["salary"]:
        pairs = col(raw, c["salary"]).map(parse_salary)
        lo = pd.to_numeric(pairs.str[0], errors="coerce")
        hi = pd.to_numeric(pairs.str[1], errors="coerce")
    elif c["salary_min"] and c["salary_max"]:
        lo = pd.to_numeric(raw[c["salary_min"]], errors="coerce").map(to_lpa)
        hi = pd.to_numeric(raw[c["salary_max"]], errors="coerce").map(to_lpa)
    else:
        lo = hi = pd.Series(float("nan"), index=raw.index)
    df["is_unpaid"] = col(raw, c["salary"]).str.lower().str.contains("unpaid")
    df["salary_listed"] = lo.gt(0) | hi.gt(0)
    valid = lo.gt(0) & hi.ge(lo) & hi.le(MAX_LPA)
    df["salary_min_lpa"] = lo.where(valid)
    df["salary_max_lpa"] = hi.where(valid)
    df["salary_mid_lpa"] = (df["salary_min_lpa"] + df["salary_max_lpa"]) / 2

    if c["experience"]:
        years = pd.to_numeric(col(raw, c["experience"]).map(parse_experience), errors="coerce")
    elif c["exp_min"]:
        years = pd.to_numeric(raw[c["exp_min"]], errors="coerce")
    else:
        years = pd.Series(float("nan"), index=raw.index)
    df["experience_level"] = years.map(level)
    df["salary_tier"] = df["salary_mid_lpa"].map(tier)
    # Sort numbers so Power BI shows levels and tiers in order, not alphabetically.
    df["experience_order"] = df["experience_level"].map({name: i for i, name in enumerate(LEVELS, 1)})
    df["salary_tier_order"] = df["salary_tier"].map({name: i for i, name in enumerate(TIERS, 1)}).astype("Int64")

    text = (col(raw, c["skills"]) + " | " + col(raw, c["description"])).str.lower()
    for name, pattern in SKILLS.items():
        df["has_" + name.lower().replace(" ", "_")] = text.str.contains(pattern, regex=True)
    # Same groups as SQL query 7.
    df["skill_group"] = "Other"
    df.loc[df["has_excel"] & ~(df["has_sql"] | df["has_python"] | df["has_power_bi"] | df["has_tableau"]), "skill_group"] = "Excel only"
    df.loc[df["has_sql"] & df["has_python"], "skill_group"] = "SQL + Python"
    df.insert(0, "job_id", range(1, len(df) + 1))
    return df


def skills_table(df):
    """One row per job and skill, for the Power BI skill chart and slicer."""
    parts = [pd.DataFrame({"job_id": df.loc[df["has_" + s.lower().replace(" ", "_")], "job_id"], "skill": s}) for s in SKILLS]
    return pd.concat(parts).sort_values("job_id", kind="stable")


def bar(series, title, filename):
    ax = series.plot.barh(figsize=(9, 5), color="#2563eb")
    ax.invert_yaxis()
    ax.set_title(title)
    ax.set_ylabel("")
    ax.bar_label(ax.containers[0], padding=3)
    plt.tight_layout()
    plt.savefig(OUT / "charts" / filename, dpi=150)
    plt.close()


def run_sql(df):
    con = duckdb.connect()
    con.register("jobs", df)
    sql = (ROOT / "sql" / "analysis_queries.sql").read_text()
    report = []
    for block in sql.split(";"):
        if "SELECT" not in block.upper():
            continue
        heading = re.search(r"-- (Q\d.*)", block)
        result = con.execute(block).df()
        report.append(f"## {heading.group(1) if heading else 'Query'}\n\n```\n{result.to_string(index=False)}\n```\n")
    (OUT / "sql_results.md").write_text("\n".join(report))
    print("\n".join(report))


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "jobs.csv")
    if not path.exists():
        sys.exit(f"Dataset not found: {path}")
    for d in ("charts", "dashboard"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    df = clean(pd.read_csv(path, low_memory=False))
    da = df[df["is_da"]]
    if da.empty:
        sys.exit("No Data Analyst rows found. Check OVERRIDE title/category.")

    df.to_csv(ROOT / "data" / "jobs_clean.csv", index=False)
    skills_table(df).to_csv(ROOT / "data" / "job_skills.csv", index=False)
    skills = pd.Series({s: int(da["has_" + s.lower().replace(" ", "_")].sum()) for s in SKILLS}).sort_values(ascending=False)
    pd.DataFrame({"skill": skills.index, "listings": skills.values,
                  "share_pct": (skills.values / len(da) * 100).round(2)}).to_csv(
        OUT / "data_analyst_skill_summary.csv", index=False)

    bar(skills, "Data Analyst skill demand", "top_15_data_analyst_skills.png")
    bar(da["city"].value_counts().drop("Unknown", errors="ignore").head(10), "Top 10 cities", "top_10_data_analyst_cities.png")
    bar(da["experience_level"].value_counts().reindex(LEVELS, fill_value=0), "Experience levels", "data_analyst_experience_levels.png")
    bar(da["salary_tier"].value_counts().reindex(TIERS, fill_value=0), "Salary tiers (midpoint)", "data_analyst_salary_tiers.png")
    run_sql(df)

    print("\nCHECK these against your README and resume:")
    print(f"Total listings: {len(df):,} | Data Analyst: {len(da):,}")
    print(f"Salary disclosed: {da['salary_listed'].sum():,} ({da['salary_listed'].mean():.2%}) | valid: {da['salary_mid_lpa'].count():,}")
    print(f"Unpaid roles (not counted as a salary): {da['is_unpaid'].sum():,}")
    print(f"Median midpoint: {da['salary_mid_lpa'].median():.2f} LPA")


if __name__ == "__main__":
    main()
