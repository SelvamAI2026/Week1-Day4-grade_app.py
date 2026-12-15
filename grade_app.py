
import streamlit as st
import pandas as pd

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Student Grade Manager",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. APPLICATION SETTINGS
# ==========================================

MIN_MARK = 0
MAX_MARK = 100
MAX_NAME_LENGTH = 30

GRADES = ["A", "B", "C", "D", "E"]

GRADE_COLORS = {
    "A": "#16a34a",
    "B": "#2563eb",
    "C": "#7c3aed",
    "D": "#d97706",
    "E": "#dc2626"
}

# ==========================================
# 3. STREAMLIT THEME STYLING
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #f4f6fc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #e5e7eb;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748b;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #312e81;
    font-weight: 700;
}

[data-testid="stForm"] {
    background-color: white;
    padding: 22px;
    border: 1px solid #e5e7eb;
    border-radius: 16px;
}

div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {
    background-color: #5b4bdb;
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: 600;
    min-height: 42px;
}

div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #4338ca;
    color: white;
}

section[data-testid="stSidebar"] {
    background-color: #eef0ff;
}

hr {
    border-color: #e2e8f0;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. GRADING LOGIC
# ==========================================

def get_grade(mark):

    if mark >= 90:
        return "A"

    elif mark >= 80:
        return "B"

    elif mark >= 70:
        return "C"

    elif mark >= 60:
        return "D"

    return "E"


def format_mark(mark):
    return f"{mark:g}"


# ==========================================
# 5. INPUT VALIDATION
# ==========================================

def clean_name(raw):

    name = " ".join((raw or "").split())

    if not name:
        return None, "Please enter a student name."

    if len(name) > MAX_NAME_LENGTH:
        return None, "Student name is too long."

    if not any(ch.isalpha() for ch in name):
        return None, "Name must contain at least one letter."

    return name.title(), None


def clean_mark(mark):

    if mark is None:
        return None, "Please enter a mark."

    if not MIN_MARK <= mark <= MAX_MARK:
        return None, "Marks must be between 0 and 100."

    if float(mark).is_integer():
        return int(mark), None

    return round(mark, 2), None


# ==========================================
# 6. SESSION STATE
# ==========================================

if "students" not in st.session_state:
    st.session_state.students = []

students = st.session_state.students


# ==========================================
# 7. APPLICATION HEADER
# ==========================================

st.title("🎓 Student Grade Manager")

st.caption(
    "Academic Performance Dashboard | "
    "Manage students, calculate grades and monitor class performance."
)

st.divider()

# ==========================================
# 8. MAIN LAYOUT
# ==========================================

left, right = st.columns([1, 2], gap="large")


# ==========================================
# 9. ADD STUDENT FORM
# ==========================================

with left:

    st.subheader("➕ Add New Student")

    with st.form("add_student", clear_on_submit=True):

        name_raw = st.text_input(
            "Student Name",
            placeholder="Enter student name",
            max_chars=MAX_NAME_LENGTH
        )

        mark_raw = st.number_input(
            "Student Mark",
            min_value=float(MIN_MARK),
            max_value=float(MAX_MARK),
            value=None,
            step=1.0,
            format="%g",
            placeholder="Enter mark (0-100)"
        )

        submitted = st.form_submit_button(
            "➕ Add Student",
            use_container_width=True
        )

    if submitted:

        name, name_error = clean_name(name_raw)

        mark, mark_error = clean_mark(mark_raw)

        if name_error:
            st.error(name_error)

        if mark_error:
            st.error(mark_error)

        if not name_error and not mark_error:

            grade = get_grade(mark)

            student = {
                "name": name,
                "mark": mark,
                "grade": grade
            }

            students.append(student)

            st.success(
                f"{name} added successfully! Grade: {grade}"
            )

            st.rerun()

    st.info(
        "💡 Enter the student's name and marks "
        "between 0 and 100."
    )


# ==========================================
# 10. CLASS PERFORMANCE METRICS
# ==========================================

with right:

    st.subheader("📊 Class Performance")

    if students:

        marks = [s["mark"] for s in students]

        total_students = len(students)

        average = sum(marks) / total_students

        highest = max(students, key=lambda s: s["mark"])

        lowest = min(students, key=lambda s: s["mark"])

        col1, col2 = st.columns(2)

        col1.metric(
            "👨‍🎓 Total Students",
            total_students
        )

        col2.metric(
            "📈 Class Average",
            f"{average:.2f}"
        )

        col3, col4 = st.columns(2)

        col3.metric(
            "🏆 Highest Mark",
            format_mark(highest["mark"]),
            highest["name"],
            delta_color="off"
        )

        col4.metric(
            "📉 Lowest Mark",
            format_mark(lowest["mark"]),
            lowest["name"],
            delta_color="off"
        )

    else:

        col1, col2 = st.columns(2)

        col1.metric("👨‍🎓 Total Students", "0")

        col2.metric("📈 Class Average", "–")

        col3, col4 = st.columns(2)

        col3.metric("🏆 Highest Mark", "–")

        col4.metric("📉 Lowest Mark", "–")

        st.info("Add students to view class statistics.")


st.divider()


# ==========================================
# 11. STUDENT RESULTS TABLE
# ==========================================

st.subheader("📋 Student Results")

if students:

    df = pd.DataFrame({

        "S.No": range(1, len(students) + 1),

        "Student Name": [
            s["name"] for s in students
        ],

        "Mark": [
            float(s["mark"]) for s in students
        ],

        "Grade": [
            s["grade"] for s in students
        ]

    })

    styled_df = df.style.map(
        lambda grade: (
            f"color: {GRADE_COLORS[grade]};"
            "font-weight: bold;"
        ),
        subset=["Grade"]
    )

    st.dataframe(
        styled_df,
        hide_index=True,
        use_container_width=True,
        column_config={

            "S.No": st.column_config.NumberColumn(
                "S.No",
                width="small"
            ),

            "Student Name": st.column_config.TextColumn(
                "Student Name",
                width="medium"
            ),

            "Mark": st.column_config.ProgressColumn(
                "Mark",
                min_value=0,
                max_value=100,
                format="%g",
                width="medium"
            ),

            "Grade": st.column_config.TextColumn(
                "Grade",
                width="small"
            )

        }
    )

else:

    st.info("No student records available yet.")


# ==========================================
# 12. GRADE DISTRIBUTION
# ==========================================

if students:

    st.divider()

    st.subheader("📊 Grade Distribution")

    grade_counts = pd.DataFrame({

        "Number of Students": [
            sum(
                s["grade"] == grade
                for s in students
            )
            for grade in GRADES
        ]

    }, index=GRADES)

    st.bar_chart(
        grade_counts,
        color="#7c3aed",
        height=250
    )


# ==========================================
# 13. DOWNLOAD STUDENT REPORT
# ==========================================

if students:

    st.divider()

    st.subheader("📥 Export Student Report")

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download CSV Report",
        data=csv_data,
        file_name="student_grade_report.csv",
        mime="text/csv"
    )


# ==========================================
# 14. SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🎓 Grade Manager")

    st.caption("Student Management System")

    st.divider()

    st.subheader("📌 Grading Scale")

    grading_scale = [
        ("A", "90 – 100"),
        ("B", "80 – 89"),
        ("C", "70 – 79"),
        ("D", "60 – 69"),
        ("E", "Below 60")
    ]

    for grade, marks in grading_scale:

        st.markdown(
            f"**:green[{grade}]** — {marks}"
            if grade == "A"
            else f"**:blue[{grade}]** — {marks}"
            if grade == "B"
            else f"**:violet[{grade}]** — {marks}"
            if grade == "C"
            else f"**:orange[{grade}]** — {marks}"
            if grade == "D"
            else f"**:red[{grade}]** — {marks}"
        )

    st.divider()

    st.subheader("⚙️ Manage Students")

    if students:

        labels = [
            f"{i}. {s['name']} ({format_mark(s['mark'])})"
            for i, s in enumerate(students, start=1)
        ]

        selected = st.selectbox(
            "Select Student",
            labels,
            index=None,
            placeholder="Choose student"
        )

        if st.button(
            "🗑️ Remove Student",
            use_container_width=True,
            disabled=selected is None
        ):

            index = labels.index(selected)

            removed = students.pop(index)

            st.toast(f"Removed {removed['name']}")

            st.rerun()

        if st.button(
            "❌ Clear All Students",
            use_container_width=True
        ):

            students.clear()

            st.rerun()

    else:

        st.caption("No students available.")


# ==========================================
# 15. FOOTER
# ==========================================

st.divider()

st.caption(
    "WEEK 1 · DAY 4 | LEARN · BUILD · OPERATE | "
    "Built with Python and Streamlit 🐍"
)
