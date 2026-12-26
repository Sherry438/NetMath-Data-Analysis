# NetMath-Data-Analysis

Exploratory analysis of NetMath (University of Illinois online math courses) enrollment records: where students come from, which courses they take, and how final grades and withdraw rates differ by student group, mentor and course.

## My role

Data analyst intern, August 20 to December 18, 2026. I produced this repository myself with the help of AI tools.

## Notebooks

| Notebook | Topic | Window |
|---|---|---|
| `01_import_and_eda` | First look at the `students`, `grades` and `finalgrades` collections | all records |
| `02_location_and_grades` | Average GPA and letter grades by state, country and city | `startDate >= 2021-08-01` |
| `03_illinois_enrollment_trends` | Enrollment trends in Illinois, out of state and abroad; records with missing locations | `term >= 120227` |
| `04_age_and_students'_success` | GPA and withdraw rate for partner, adult and other students | AY 2021-22 to 2025-26 |
| `05_mentor_and_students'_success` | GPA and withdraw rate by mentor | AY 2018-19 to 2025-26 |
| `06_grade_distribution_by_course` | Letter-grade distribution by course | Summer 2020-2022; AY 2023-24 to 2025-26 |

`src/mongo_connect.py` opens the database connection, `src/location.py` cleans the address fields, `src/grades.py` holds the letter-grade to GPA scale, and `figures/` holds exported charts by notebook number.

## Data and methods

The `students` collection has 28,639 enrollment records from 22,530 unique NetIDs. One `students` document is one enrollment, so a person who takes several courses has several rows.

- Final grades are joined from `finalgrades` and converted to a 4.0 scale. `W` and `Abs` have no GPA.
- Withdraw rate = withdrawn enrollments / enrollments with a known outcome. Active enrollments are left out.
- Averages based on fewer than 15 records are hidden, left out or flagged in most comparisons.

## Findings

- **Student group (AY 2021-22 to 2025-26):** partner high school enrollments average a 3.63 GPA with a 4.1% withdraw rate. Non-partner, non-adult enrollments average 3.49 and 22.5%; non-partner adult enrollments average 2.88 and 45.2%. The groups take different courses, so notebook 04 also compares them within MATH 241 and MATH 257.
- **Illinois enrollments (since AY 2021-22):** 2,195 of 3,302 come from partner high schools.
- **Grades by course:** in the AY term, the share of A-range grades runs from 33% (MATH 448, N = 27) to 77% (MATH 441, N = 134) among the seven courses covered here. A teammate covers MATH 241-423 for the AY term.
- **Missing locations:** 31.7% of all records have no location, and almost all of them are summer enrollments.

## Setup

The data is in NetMath's internal MongoDB. The notebooks can only be re-run by someone with authorized access; the data is not included in this repository.

1. `pip install -r requirements.txt`
2. Open the SSH tunnel to the database (local port 27019).
3. Copy `.env.example` to `.env` in the project root and fill in `MONGO_USER` and `MONGO_PASSWORD`. Optional: `MONGO_HOST`, `MONGO_PORT`, `MONGO_DB`, `MONGO_AUTH_SOURCE`.
4. Run the notebooks from the `notebooks/` folder.

## Limitations

- Final grades for Summer 2024 and later are not in the database, so the summer analysis uses 2020-2022.
- Summer enrollments have almost no address data, which leaves about a third of all records without a location.
- All comparisons are descriptive. They do not show that location, mentor or student group causes a difference in grades.

## Collections used

| Collection | Used for |
|---|---|
| `students` | One enrollment per document: term, course, status, mentor, address, student group |
| `finalgrades` | Final letter grade, linked from `students.finalGrade` |
| `netmathgrades` | Exam and assignment scores, linked by `student` (notebook 02) |
| `grades` | Looked at in notebook 01 only |
