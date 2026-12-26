import numpy as np
import pandas as pd

# "W" (withdraw) and "Abs" are left out on purpose: they map to a missing GPA.
GRADE_TO_GPA = {
    "A+": 4.0, "A": 4.0, "A-": 3.7,
    "B+": 3.3, "B": 3.0, "B-": 2.7,
    "C+": 2.3, "C": 2.0, "C-": 1.7,
    "D+": 1.3, "D": 1.0, "D-": 0.7,
    "F": 0.0,
}

GRADE_SCALE = list(GRADE_TO_GPA)  # A+ ... F, highest to lowest
A_RANGE = ["A+", "A", "A-"]
DF_RANGE = ["D+", "D", "D-", "F"]


def attach_final_grades(df, db):
    """Add finalGradeLetter + grade_source to an enrollment table (see notebook 06, Part 1 §1.4)."""
    df = df.drop(columns=["finalGradeLetter", "grade_source"], errors="ignore").copy()
    if "finalGrade" not in df:
        df["finalGrade"] = None

    # route 1: students.finalGrade -> finalgrades._id
    pointer = pd.DataFrame(list(db.finalgrades.find(
        {"_id": {"$in": df["finalGrade"].dropna().tolist()}}, {"grade": 1}
    )), columns=["_id", "grade"]).rename(columns={"_id": "finalGrade", "grade": "grade_by_pointer"})

    # route 2: finalgrades.student -> students._id
    backref = pd.DataFrame(list(db.finalgrades.find(
        {"student": {"$in": df["_id"].tolist()}}, {"student": 1, "grade": 1, "created": 1}
    )), columns=["student", "grade", "created"])
    print("finalgrades docs pointing to these enrollments:", len(backref),
          "| enrollments with more than one:", (backref["student"].value_counts() > 1).sum())
    backref = (backref.sort_values("created").drop_duplicates("student", keep="last")
               .rename(columns={"student": "_id", "grade": "grade_by_backref"})[["_id", "grade_by_backref"]])

    rows_before = len(df)
    df = df.merge(pointer, on="finalGrade", how="left").merge(backref, on="_id", how="left")
    assert len(df) == rows_before

    conflicts = df["grade_by_pointer"].notna() & df["grade_by_backref"].notna() & \
                (df["grade_by_pointer"] != df["grade_by_backref"])
    print("routes disagree:", conflicts.sum())

    df["finalGradeLetter"] = df["grade_by_pointer"].fillna(df["grade_by_backref"])
    df["grade_source"] = np.select(
        [df["grade_by_pointer"].notna(), df["grade_by_backref"].notna()],
        ["students.finalGrade", "finalgrades.student"], default="not matched",
    )
    return df.drop(columns=["grade_by_pointer", "grade_by_backref"])
