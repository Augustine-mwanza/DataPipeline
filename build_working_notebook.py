import nbformat as nbf
from pathlib import Path

notebook = nbf.v4.new_notebook()
notebook["metadata"] = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3"
    },
    "language_info": {"name": "python", "version": "3"}
}

cells = []

def markdown(text):
    cells.append(nbf.v4.new_markdown_cell(text))

def code(text):
    cells.append(nbf.v4.new_code_cell(text))

markdown("# SMA 3242 - Data Analytics I\n## Question 1: University Attendance and Assessment")
markdown(
    "A Kenyan university wants to determine how class attendance and assessment performance vary across academic programmes. "
    "All records are synthetic, and missing or unusual values must be treated transparently rather than assumed to be errors."
)

markdown("## Stage 0 - Define the analytical task")
markdown(
    "**Two data questions**\n\n"
    "1. How do mean attendance percentage and assessment performance vary among academic programmes?\n"
    "2. Which programmes or student groups show lower attendance or passing rates and may need targeted academic support?\n\n"
    "**Intended users and decision:** The intended users are academic support committee members and programme coordinators. "
    "The analysis could inform decisions about attendance follow-up, revision sessions, or extra assessment support."
)

markdown("## Stage 1 - Import libraries")
code(
    'import pandas as pd\n'
    'import matplotlib.pyplot as plt\n'
    '\n'
    'pd.set_option("display.max_columns", None)\n'
    'print("Libraries imported.")'
)

markdown("## Stage 2 - Load the raw datasets")
code(
    'from pathlib import Path\n'
    '\n'
    'notebook_dir = Path.cwd()\n'
    'workbook_path = notebook_dir / "Q1_University_Attendance_and_Assessment.xlsx"\n'
    'if not workbook_path.exists():\n'
    '    workbook_path = notebook_dir.parent / "Q1_University_Attendance_and_Assessment.xlsx"\n'
    '\n'
    'attendance_raw = pd.read_excel(workbook_path, sheet_name="Attendance_Raw")\n'
    'assessment_raw = pd.read_excel(workbook_path, sheet_name="Assessment_Raw")\n'
    '\n'
    'print("Workbook:", workbook_path)\n'
    'print("Attendance_Raw shape:", attendance_raw.shape)\n'
    'print("Assessment_Raw shape:", assessment_raw.shape)\n'
    'display(attendance_raw.head())\n'
    'display(assessment_raw.head())'
)
markdown(
    "**Raw data interpretation:** Attendance_Raw contains 123 rows and 7 columns, while Assessment_Raw contains 116 rows and 5 columns. "
    "The previews show that identifiers, categories, and a few numeric values may need standardisation or validation."
)

markdown("## Stage 3 - Inspect and understand")
code(
    'print("Attendance columns:", attendance_raw.columns.tolist())\n'
    'print("Assessment columns:", assessment_raw.columns.tolist())\n'
    'print("\\nAttendance data types and structure")\n'
    'attendance_raw.info()\n'
    'print("\\nAssessment data types and structure")\n'
    'assessment_raw.info()\n'
    '\n'
    'print("\\nAttendance descriptive statistics")\n'
    'display(attendance_raw.describe(include="all").transpose())\n'
    'print("\\nAssessment descriptive statistics")\n'
    'display(assessment_raw.describe(include="all").transpose())\n'
    '\n'
    'print("Unique attendance student IDs:", attendance_raw["student_id"].nunique())\n'
    'print("Unique assessment student IDs:", assessment_raw["student_id"].nunique())'
)
markdown(
    "**Dataset understanding:** Each Attendance_Raw row represents one student's attendance record for the observed period. "
    "Each Assessment_Raw row represents one student's assessment summary. Both datasets should connect one-to-one through `student_id`.\n\n"
    "`sessions_attended` is a count of classes attended, while `sessions_scheduled` is the count of classes planned. "
    "`weekly_study_hours` is self-reported study time per week. `cat_marks_30` is a CAT score out of 30, and "
    "`exam_marks_70` is an examination score out of 70."
)

markdown("## Stage 4 - Validate raw data quality")
code(
    'quality = pd.DataFrame({\n'
    '    "table": ["Attendance_Raw", "Assessment_Raw"],\n'
    '    "rows": [len(attendance_raw), len(assessment_raw)],\n'
    '    "exact_duplicate_rows": [attendance_raw.duplicated().sum(), assessment_raw.duplicated().sum()],\n'
    '    "missing_cells": [int(attendance_raw.isna().sum().sum()), int(assessment_raw.isna().sum().sum())],\n'
    '    "duplicate_student_ids": [attendance_raw["student_id"].duplicated().sum(), assessment_raw["student_id"].duplicated().sum()]'
    '})\n'
    'display(quality)\n'
    '\n'
    'print("Missing values - attendance")\n'
    'display(attendance_raw.isna().sum().to_frame("missing_count"))\n'
    'print("Missing values - assessment")\n'
    'display(assessment_raw.isna().sum().to_frame("missing_count"))\n'
    '\n'
    'print("Raw programme values:")\n'
    'print(attendance_raw["programme"].value_counts(dropna=False).to_string())\n'
    'print("\\nRaw assignment-submission values:")\n'
    'print(assessment_raw["assignment_submitted"].value_counts(dropna=False).to_string())'
)
code(
    'attendance_invalid_mask = (\n'
    '    attendance_raw["sessions_attended"].lt(0)\n'
    '    | attendance_raw["sessions_attended"].gt(attendance_raw["sessions_scheduled"])\n'
    ')\n'
    'cat_invalid_mask = assessment_raw["cat_marks_30"].lt(0) | assessment_raw["cat_marks_30"].gt(30)\n'
    'exam_invalid_mask = assessment_raw["exam_marks_70"].lt(0) | assessment_raw["exam_marks_70"].gt(70)\n'
    '\n'
    'range_check = pd.DataFrame({\n'
    '    "check": ["sessions_attended outside 0-sessions_scheduled", "CAT outside 0-30", "Exam outside 0-70"],\n'
    '    "invalid_count": [int(attendance_invalid_mask.sum()), int(cat_invalid_mask.sum()), int(exam_invalid_mask.sum())]\n'
    '})\n'
    'display(range_check)\n'
    '\n'
    'print("Invalid attendance records:")\n'
    'display(attendance_raw.loc[attendance_invalid_mask, ["student_id", "sessions_scheduled", "sessions_attended"]])\n'
    'print("Invalid assessment records:")\n'
    'display(assessment_raw.loc[cat_invalid_mask | exam_invalid_mask, ["student_id", "cat_marks_30", "exam_marks_70"]])\n'
    'print("Largest self-reported study-hours values:")\n'
    'display(attendance_raw.nlargest(5, "weekly_study_hours")[["student_id", "programme", "weekly_study_hours"]])'
)
markdown(
    "**Quality interpretation:** Exact duplicate rows and duplicate student IDs, missing values, inconsistent programme/submission spellings, "
    "and values outside valid ranges are present. The unusually large study-hours value should be reviewed because it may affect averages, "
    "but it is not removed automatically. Missing CAT or exam marks must remain missing: replacing them with zero would imply that a student "
    "received a mark when no assessment result was actually recorded."
)

markdown("## Stage 5 - Clean and prepare")
code(
    'attendance_clean = attendance_raw.copy()\n'
    'assessment_clean = assessment_raw.copy()\n'
    '\n'
    'attendance_initial_rows = len(attendance_clean)\n'
    'assessment_initial_rows = len(assessment_clean)\n'
    '\n'
    'attendance_clean = attendance_clean.drop_duplicates()\n'
    'assessment_clean = assessment_clean.drop_duplicates()\n'
    '\n'
    'attendance_clean["student_id"] = attendance_clean["student_id"].astype(str).str.strip().str.upper()\n'
    'assessment_clean["student_id"] = assessment_clean["student_id"].astype(str).str.strip().str.upper()\n'
    '\n'
    'attendance_clean["programme"] = attendance_clean["programme"].astype(str).str.strip().str.title()\n'
    'attendance_clean["programme"] = attendance_clean["programme"].replace({"Statitics": "Statistics"})\n'
    'assessment_clean["assignment_submitted"] = assessment_clean["assignment_submitted"].astype(str).str.strip().str.title()\n'
    '\n'
    'attendance_numeric = ["year_of_study", "sessions_scheduled", "sessions_attended", "weekly_study_hours"]\n'
    'assessment_numeric = ["cat_marks_30", "exam_marks_70"]\n'
    'for column in attendance_numeric:\n'
    '    attendance_clean[column] = pd.to_numeric(attendance_clean[column], errors="coerce")\n'
    'for column in assessment_numeric:\n'
    '    assessment_clean[column] = pd.to_numeric(assessment_clean[column], errors="coerce")\n'
    '\n'
    'attendance_clean.loc[\n'
    '    attendance_clean["sessions_attended"].lt(0)\n'
    '    | attendance_clean["sessions_attended"].gt(attendance_clean["sessions_scheduled"]),\n'
    '    "sessions_attended"\n'
    '] = pd.NA\n'
    'assessment_clean.loc[assessment_clean["cat_marks_30"].lt(0) | assessment_clean["cat_marks_30"].gt(30), "cat_marks_30"] = pd.NA\n'
    'assessment_clean.loc[assessment_clean["exam_marks_70"].lt(0) | assessment_clean["exam_marks_70"].gt(70), "exam_marks_70"] = pd.NA\n'
    '\n'
    'cleaning_log = pd.DataFrame({\n'
    '    "dataset": ["Attendance_Raw", "Assessment_Raw"],\n'
    '    "initial_rows": [attendance_initial_rows, assessment_initial_rows],\n'
    '    "final_rows": [len(attendance_clean), len(assessment_clean)],\n'
    '    "rows_removed_as_exact_duplicates": [attendance_initial_rows - len(attendance_clean), assessment_initial_rows - len(assessment_clean)],\n'
    '    "missing_values_after_cleaning": [int(attendance_clean.isna().sum().sum()), int(assessment_clean.isna().sum().sum())]\n'
    '})\n'
    'display(cleaning_log)\n'
    '\n'
    'print("Cleaned programme values:")\n'
    'print(attendance_clean["programme"].value_counts(dropna=False).to_string())\n'
    'print("\\nCleaned assignment values:")\n'
    'print(assessment_clean["assignment_submitted"].value_counts(dropna=False).to_string())\n'
    'print("\\nRemaining duplicate student IDs:", attendance_clean["student_id"].duplicated().sum(), assessment_clean["student_id"].duplicated().sum())'
)
markdown(
    "**Cleaning decision:** Exact duplicate imports were removed. Student IDs and categories were trimmed and standardised. "
    "Numeric columns were coerced to numeric types. Impossible attendance and mark values were converted to missing values because they violate "
    "the stated validity constraints. Missing original values remain missing, and the 72-hours observation was preserved for review rather than "
    "silently deleted."
)

markdown("## Stage 6 - Merge and engineer features")
code(
    'attendance_only_ids = sorted(set(attendance_clean["student_id"]) - set(assessment_clean["student_id"]))\n'
    'assessment_only_ids = sorted(set(assessment_clean["student_id"]) - set(attendance_clean["student_id"]))\n'
    '\n'
    'joined = attendance_clean.merge(\n'
    '    assessment_clean,\n'
    '    on="student_id",\n'
    '    how="left",\n'
    '    validate="one_to_one",\n'
    '    indicator=True\n'
    ')\n'
    '\n'
    'print("Joined shape:", joined.shape)\n'
    'print("Attendance records without assessment:", len(attendance_only_ids))\n'
    'print("Assessment IDs without attendance:", len(assessment_only_ids))\n'
    'print("First unmatched attendance IDs:", attendance_only_ids[:10])\n'
    'print("Assessment-only IDs:", assessment_only_ids[:10])\n'
    'print("\\nMerge indicator counts:")\n'
    'print(joined["_merge"].value_counts().to_string())\n'
    'print("\\nStudent rows before left join:", len(attendance_clean))\n'
    'print("Student rows after left join:", len(joined))\n'
    'print("Duplicate student IDs after join:", joined["student_id"].duplicated().sum())'
)
markdown(
    "The left join retained every attendance record and added matching assessment fields. A one-to-one join is appropriate because "
    "each cleaned table should contain at most one record per student. The row count and duplicate-ID check verify that the merge "
    "did not multiply attendance records."
)
code(
    'joined["attendance_pct"] = 100 * joined["sessions_attended"] / joined["sessions_scheduled"]\n'
    'joined["final_mark"] = joined["cat_marks_30"] + joined["exam_marks_70"]\n'
    '\n'
    'joined["pass_status"] = pd.NA\n'
    'joined.loc[joined["final_mark"].ge(50), "pass_status"] = "Pass"\n'
    'joined.loc[joined["final_mark"].notna() & joined["final_mark"].lt(50), "pass_status"] = "Fail"\n'
    'joined.loc[joined["final_mark"].isna(), "pass_status"] = "Not assessed"\n'
    '\n'
    'engineered_check = pd.DataFrame({\n'
    '    "variable": ["attendance_pct", "final_mark", "pass_status"],\n'
    '    "missing_count": [int(joined["attendance_pct"].isna().sum()), int(joined["final_mark"].isna().sum()), int(joined["pass_status"].isna().sum())],\n'
    '    "minimum": [joined["attendance_pct"].min(), joined["final_mark"].min(), None],\n'
    '    "maximum": [joined["attendance_pct"].max(), joined["final_mark"].max(), None]\n'
    '})\n'
    'display(engineered_check)\n'
    'display(joined[[\"student_id\", \"programme\", \"attendance_pct\", \"cat_marks_30\", \"exam_marks_70\", \"final_mark\", \"pass_status\"]].head(10))'
)
markdown(
    "`final_mark` is calculated only when both component marks are available, because each assessment has a final maximum of 100. "
    "`attendance_pct` is the percentage of scheduled sessions attended. For performance summaries, records with a valid non-missing "
    "`final_mark` are eligible. Records with missing or invalid final marks are excluded from mark and pass-rate calculations."
)

markdown("## Stage 7 - Analyze and interpret")
code(
    'valid_assessment = joined["final_mark"].notna()\n'
    '\n'
    'programme_summary = joined.groupby("programme", dropna=False).agg(\n'
    '    mean_attendance_pct=("attendance_pct", "mean"),\n'
    '    mean_final_mark=("final_mark", "mean"),\n'
    '    valid_final_mark_count=("final_mark", "count"),\n'
    ').reset_index()\n'
    '\n'
    'programme_assessed_pass = (\n'
    '    joined.loc[valid_assessment]\n'
    '    .groupby("programme")\n'
    '    .agg(passing_students=("pass_status", lambda x: x.eq("Pass").sum()), assessed_students=("final_mark", "count"))\n'
    '    .reset_index()\n'
    ')\n'
    'programme_assessed_pass["pass_percentage_assessed"] = 100 * programme_assessed_pass["passing_students"] / programme_assessed_pass["assessed_students"]\n'
    '\n'
    'programme_summary = programme_summary.merge(programme_assessed_pass, on="programme", how="left")\n'
    'programme_summary = programme_summary.sort_values(\"programme\")\n'
    'display(programme_summary)\n'
    '\n'
    'performance_records = joined.loc[joined[\"attendance_pct\"].notna() & joined[\"final_mark\"].notna(), [\"attendance_pct\", \"final_mark\"]]\n'
    'print(\"Pearson correlation between attendance_pct and final_mark:\", round(performance_records[\"attendance_pct\"].corr(performance_records[\"final_mark\"]), 3))'
)
markdown(
    "**Interpretation:** Compare the programme means and valid assessed counts, not just the largest or smallest average. "
    "The pass percentage uses the number of valid assessed students as its denominator. "
    "A positive correlation or similar pattern may indicate an association between attendance and marks, but it does not prove causation "
    "because study habits, prior attainment, teaching quality, missing records, and other factors may explain the relationship."
)

markdown("## Stage 8 - Visualize results")
code(
    'plt.figure(figsize=(8, 5))\n'
    'plt.bar(programme_summary["programme"], programme_summary["mean_final_mark"], color="steelblue")\n'
    'plt.title("Mean Final Mark by Academic Programme")\n'
    'plt.xlabel("Academic Programme")\n'
    'plt.ylabel("Mean Final Mark (out of 100)")\n'
    'plt.xticks(rotation=20, ha="right")\n'
    'plt.ylim(0, 100)\n'
    'plt.tight_layout()\n'
    'plt.show()\n'
    '\n'
    'plt.figure(figsize=(7, 5))\n'
    'plt.scatter(joined[\"attendance_pct\"], joined[\"final_mark\"], alpha=0.6)\n'
    'plt.title("Attendance Percentage versus Final Mark")\n'
    'plt.xlabel("Attendance Percentage")\n'
    'plt.ylabel("Final Mark (out of 100)")\n'
    'plt.tight_layout()\n'
    'plt.show()'
)
markdown(
    "**Chart interpretation:** The bar chart shows mean valid final marks for each programme. The scatterplot checks whether higher attendance "
    "tends to coincide with higher marks. Both charts include only records with valid plotted values."
)

markdown("## Stage 9 - Investigate unusual cases")
code(
    'unusual_study = joined.loc[joined["weekly_study_hours"].ge(40),\n'
    '                         ["student_id", "programme", "weekly_study_hours", "attendance_pct", "final_mark", "pass_status"]]\n'
    'print("Suspiciously large study-hours records (>=40):")\n'
    'display(unusual_study)\n'
    '\n'
    'study_mean_all = joined["weekly_study_hours"].mean()\n'
    'study_mean_excluding_40 = joined.loc[joined["weekly_study_hours"].lt(40), "weekly_study_hours"].mean()\n'
    'print("Mean weekly study hours including unusual values:", round(study_mean_all, 2))\n'
    'print("Mean weekly study hours excluding values >=40:", round(study_mean_excluding_40, 2))'
)
markdown(
    "The 72-hours observation is potentially suspicious because it is far above the rest of the distribution. "
    "It was preserved for transparency. It can raise the overall study-hours average and could weaken or distort a relationship if used."
)

markdown("## Stage 10 - Export and communicate")
code(
    'cleaned_path = notebook_dir / "Q1_Cleaned_Student_Summary.csv"\n'
    'summary_path = notebook_dir / "Q1_Programme_Summary.csv"\n'
    '\n'
    'joined.drop(columns=[\"_merge\"]).to_csv(cleaned_path, index=False)\n'
    'programme_summary.to_csv(summary_path, index=False)\n'
    '\n'
    'print("Exported:", cleaned_path)\n'
    'print("Exported:", summary_path)\n'
    'print("\\nProgramme summary preview:")\n'
    'display(programme_summary)'
)
markdown(
    "**Recommendation:** For programmes with lower mean attendance or lower mean valid final marks, the academic support committee could prioritise "
    "attendance reminders and targeted revision or advising sessions. It should first verify that each programme has enough assessed records "
    "and review the 72-hours observation, invalid records, and missing marks with the data owner.\n\n"
    "**Caution:** This is a descriptive, observational exercise. It does not establish causation, and the student-level relationship may be "
    "affected by missing data, small programme sample sizes, and unmeasured factors."
)

notebook["cells"] = cells
target = Path(r"C:\Users\PC\OneDrive\Desktop\DataPipeline\sma3242groupwork\working.ipynb")
target.parent.mkdir(parents=True, exist_ok=True)
nbf.write(notebook, str(target))
print(target)
