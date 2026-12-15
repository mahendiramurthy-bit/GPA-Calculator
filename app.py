from flask import Flask, render_template, request

app = Flask(__name__)

# Standard 10-point grading scale mapping (edit points or grades here)
GRADE_POINTS = {
    "O": 10,
    "A+": 9,
    "A": 8,
    "B+": 7,
    "B": 6,
    "C": 5,
    "F": 0,
}

DEFAULT_ROW_COUNT = 3


def get_performance_status(gpa: float, has_fail: bool) -> str:
    """Return a performance classification based on GPA and failing grades."""
    if has_fail or gpa < 5.0:
        return "Fail"
    if gpa >= 8.5:
        return "Distinction"
    if gpa >= 6.5:
        return "First Class"
    return "Pass"


def calculate_gpa(rows: list[dict]) -> tuple[dict | None, str | None]:
    """Validate subject rows and compute GPA, earned credits, and status."""
    total_weighted_points = 0.0
    total_credits = 0.0
    earned_credits = 0.0
    has_fail = False
    valid_count = 0

    for idx, row in enumerate(rows, start=1):
        name = row["name"]
        credits_raw = row["credits"]
        grade = row["grade"]

        # Skip rows left completely blank
        if not name and not credits_raw and not grade:
            continue

        if not credits_raw:
            return None, f"Row {idx}: Please enter credits."

        try:
            credits = float(credits_raw)
        except ValueError:
            return None, f"Row {idx}: Credits must be a valid number."

        if credits <= 0:
            return None, f"Row {idx}: Credits must be greater than 0."

        if grade not in GRADE_POINTS:
            return None, f"Row {idx}: Please select a valid grade."

        points = GRADE_POINTS[grade]
        total_weighted_points += credits * points
        total_credits += credits
        if grade == "F":
            has_fail = True
        else:
            earned_credits += credits
        valid_count += 1

    if valid_count == 0 or total_credits <= 0:
        return None, "Please enter at least one subject with valid credits and a grade."

    gpa = round(total_weighted_points / total_credits, 2)
    status = get_performance_status(gpa, has_fail)

    def format_credits(value: float) -> int | float:
        return int(value) if value.is_integer() else round(value, 2)

    return {
        "gpa": f"{gpa:.2f}",
        "gpa_value": gpa,
        "total_credits": format_credits(total_credits),
        "earned_credits": format_credits(earned_credits),
        "subjects_count": valid_count,
        "status": status,
    }, None


def empty_rows(count: int = DEFAULT_ROW_COUNT) -> list[dict]:
    """Return a list of blank subject row dictionaries."""
    return [{"name": "", "credits": "", "grade": ""} for _ in range(count)]


@app.route("/", methods=["GET", "POST"])
def index():
    rows = empty_rows()
    result = None
    error = None

    if request.method == "POST":
        names = request.form.getlist("subject_name[]")
        credits_list = request.form.getlist("credits[]")
        grades = request.form.getlist("grade[]")

        row_count = max(len(names), len(credits_list), len(grades))
        rows = []
        for i in range(row_count):
            rows.append(
                {
                    "name": names[i].strip() if i < len(names) else "",
                    "credits": credits_list[i].strip() if i < len(credits_list) else "",
                    "grade": grades[i].strip() if i < len(grades) else "",
                }
            )

        if not rows:
            rows = empty_rows()

        result, error = calculate_gpa(rows)

    return render_template(
        "index.html",
        rows=rows,
        grade_points=GRADE_POINTS,
        result=result,
        error=error,
    )


if __name__ == "__main__":
    app.run(debug=True)
