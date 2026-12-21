
import streamlit as st
import json
import os
from datetime import datetime

# ==========================================
# STUDENT MANAGEMENT SYSTEM
# ==========================================

st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide"
)

# ==========================================
# VARIABLES AND TUPLES
# ==========================================

FILE_NAME = "students_data.json"

SUBJECTS = (
    "Mathematics",
    "Physics",
    "Chemistry",
    "English",
    "Computer Science"
)

# ==========================================
# FUNCTIONS
# ==========================================

def load_students():
    """Load student records from JSON file."""

    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return []

    return []


def save_students():
    """Save student records to JSON file."""

    with open(FILE_NAME, "w") as file:
        json.dump(st.session_state.students, file, indent=4)


def calculate_percentage(marks):
    """Calculate average percentage."""

    total = sum(marks.values())
    percentage = total / len(SUBJECTS)

    return round(percentage, 2)


def calculate_grade(percentage):
    """Calculate student grade."""

    if percentage >= 80:
        return "A+"
    elif percentage >= 70:
        return "A"
    elif percentage >= 60:
        return "B"
    elif percentage >= 50:
        return "C"
    elif percentage >= 40:
        return "D"
    else:
        return "F"


def add_student(name, age, student_class, email, marks):
    """Add a new student."""

    student_ids = [
        student["id"] for student in st.session_state.students
    ]

    new_id = max(student_ids, default=1000) + 1

    percentage = calculate_percentage(marks)

    student = {
        "id": new_id,
        "name": name,
        "age": age,
        "class": student_class,
        "email": email,
        "marks": marks,
        "percentage": percentage,
        "grade": calculate_grade(percentage),
        "date": datetime.now().strftime("%Y-%m-%d")
    }

    st.session_state.students.append(student)
    save_students()


def search_student(keyword):
    """Search students by name or ID."""

    results = []

    for student in st.session_state.students:
        if (
            keyword.lower() in student["name"].lower()
            or keyword == str(student["id"])
        ):
            results.append(student)

    return results


def update_student(student_id, name, age, student_class, email, marks):
    """Update existing student information."""

    for student in st.session_state.students:

        if student["id"] == student_id:

            student["name"] = name
            student["age"] = age
            student["class"] = student_class
            student["email"] = email
            student["marks"] = marks

            student["percentage"] = calculate_percentage(marks)
            student["grade"] = calculate_grade(
                student["percentage"]
            )

            save_students()
            return True

    return False


def delete_student(student_id):
    """Delete a student record."""

    for index, student in enumerate(st.session_state.students):

        if student["id"] == student_id:

            del st.session_state.students[index]
            save_students()
            return True

    return False


# ==========================================
# INITIALIZE STUDENT LIST
# ==========================================

if "students" not in st.session_state:
    st.session_state.students = load_students()


# ==========================================
# CUSTOM WEBSITE DESIGN
# ==========================================

st.markdown("""
<style>

.main {
    background-color: #f5f7fb;
}

h1 {
    color: #17365D;
}

.stButton button {
    border-radius: 8px;
    font-weight: bold;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🎓 Student Portal")
st.sidebar.write("Management System")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Student",
        "View Students",
        "Search Student",
        "Update Student",
        "Delete Student",
        "Student Reports"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Student Management System\n\n"
    "Created using Python and Streamlit."
)


# ==========================================
# DASHBOARD
# ==========================================

if menu == "Dashboard":

    st.title("🎓 Student Management Dashboard")

    st.write(
        "Welcome to your Student Management System!"
    )

    students = st.session_state.students

    total_students = len(students)

    average_percentage = (
        sum(s["percentage"] for s in students) / total_students
        if total_students else 0
    )

    passed_students = sum(
        1 for s in students if s["percentage"] >= 40
    )

    failed_students = total_students - passed_students

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", total_students)
    col2.metric("Average Percentage", f"{average_percentage:.2f}%")
    col3.metric("Passed Students", passed_students)
    col4.metric("Failed Students", failed_students)

    st.divider()

    st.subheader("📋 Recent Student Records")

    if students:

        # Slicing: Display the latest five records.
        recent_students = students[-5:][::-1]

        st.dataframe(
            [
                {
                    "ID": s["id"],
                    "Name": s["name"],
                    "Class": s["class"],
                    "Percentage": f"{s['percentage']}%",
                    "Grade": s["grade"]
                }
                for s in recent_students
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No student records found. "
            "Go to Add Student to register your first student."
        )


# ==========================================
# ADD STUDENT
# ==========================================

elif menu == "Add Student":

    st.title("➕ Add New Student")

    st.write("Enter the student's information below.")

    with st.form("add_student_form"):

        name = st.text_input("Student Name")

        col1, col2 = st.columns(2)

        with col1:
            age = st.number_input(
                "Age",
                min_value=5,
                max_value=100,
                value=18
            )

        with col2:
            student_class = st.selectbox(
                "Class",
                ["Class 9", "Class 10", "First Year", "Second Year", "Other"]
            )

        email = st.text_input("Email Address")

        st.subheader("📚 Subject Marks")

        marks = {}

        col1, col2 = st.columns(2)

        for index, subject in enumerate(SUBJECTS):

            with (col1 if index % 2 == 0 else col2):

                marks[subject] = st.number_input(
                    subject,
                    min_value=0,
                    max_value=100,
                    value=0,
                    key=f"add_{subject}"
                )

        submitted = st.form_submit_button(
            "Register Student",
            use_container_width=True
        )

        if submitted:

            if not name.strip():
                st.error("Please enter the student's name.")

            elif not email.strip():
                st.error("Please enter the student's email.")

            else:

                add_student(
                    name.strip(),
                    age,
                    student_class,
                    email.strip(),
                    marks
                )

                st.success("Student registered successfully! 🎉")
                st.rerun()


# ==========================================
# VIEW STUDENTS
# ==========================================

elif menu == "View Students":

    st.title("👨‍🎓 All Student Records")

    students = st.session_state.students

    if students:

        student_table = []

        for student in students:

            student_table.append({
                "ID": student["id"],
                "Name": student["name"],
                "Age": student["age"],
                "Class": student["class"],
                "Email": student["email"],
                "Percentage": f"{student['percentage']}%",
                "Grade": student["grade"]
            })

        st.dataframe(
            student_table,
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"Total records: {len(students)}")

    else:
        st.warning("No students have been registered yet.")


# ==========================================
# SEARCH STUDENT
# ==========================================

elif menu == "Search Student":

    st.title("🔍 Search Student")

    keyword = st.text_input(
        "Enter student name or ID"
    )

    if keyword:

        results = search_student(keyword.strip())

        if results:

            st.success(f"Found {len(results)} student(s).")

            for student in results:

                with st.expander(
                    f"{student['name']} — ID: {student['id']}"
                ):

                    st.write("Age:", student["age"])
                    st.write("Class:", student["class"])
                    st.write("Email:", student["email"])
                    st.write("Percentage:", student["percentage"], "%")
                    st.write("Grade:", student["grade"])
                    st.write("Subject Marks:", student["marks"])

        else:
            st.error("No matching student found.")


# ==========================================
# UPDATE STUDENT
# ==========================================

elif menu == "Update Student":

    st.title("✏️ Update Student Information")

    students = st.session_state.students

    if students:

        student_ids = [s["id"] for s in students]

        selected_id = st.selectbox(
            "Select Student ID",
            student_ids
        )

        # Indexing: Find the selected student.
        selected_student = next(
            s for s in students if s["id"] == selected_id
        )

        with st.form("update_student_form"):

            name = st.text_input(
                "Student Name",
                value=selected_student["name"]
            )

            age = st.number_input(
                "Age",
                min_value=5,
                max_value=100,
                value=selected_student["age"]
            )

            student_class = st.selectbox(
                "Class",
                ["Class 9", "Class 10", "First Year", "Second Year", "Other"],
                index=[
                    "Class 9", "Class 10", "First Year",
                    "Second Year", "Other"
                ].index(selected_student["class"])
                if selected_student["class"] in [
                    "Class 9", "Class 10", "First Year",
                    "Second Year", "Other"
                ] else 0
            )

            email = st.text_input(
                "Email",
                value=selected_student["email"]
            )

            st.subheader("Update Subject Marks")

            marks = {}

            for subject in SUBJECTS:

                marks[subject] = st.number_input(
                    subject,
                    min_value=0,
                    max_value=100,
                    value=selected_student["marks"][subject],
                    key=f"update_{subject}"
                )

            submitted = st.form_submit_button(
                "Save Changes",
                use_container_width=True
            )

            if submitted:

                if not name.strip() or not email.strip():
                    st.error("Name and email cannot be empty.")

                else:

                    update_student(
                        selected_id,
                        name.strip(),
                        age,
                        student_class,
                        email.strip(),
                        marks
                    )

                    st.success("Student updated successfully!")
                    st.rerun()

    else:
        st.info("No student records available to update.")


# ==========================================
# DELETE STUDENT
# ==========================================

elif menu == "Delete Student":

    st.title("🗑️ Delete Student Record")

    students = st.session_state.students

    if students:

        student_ids = [s["id"] for s in students]

        selected_id = st.selectbox(
            "Select Student ID to delete",
            student_ids
        )

        selected_student = next(
            s for s in students if s["id"] == selected_id
        )

        st.warning(
            f"You selected: {selected_student['name']}"
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this record."
        )

        if st.button(
            "Delete Student",
            type="primary",
            disabled=not confirm
        ):

            delete_student(selected_id)

            st.success("Student record deleted successfully!")
            st.rerun()

    else:
        st.info("There are no student records to delete.")


# ==========================================
# STUDENT REPORTS
# ==========================================

elif menu == "Student Reports":

    st.title("📊 Student Performance Reports")

    students = st.session_state.students

    if students:

        percentages = [
            s["percentage"] for s in students
        ]

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Highest Percentage",
                f"{max(percentages)}%"
            )

        with col2:

            st.metric(
                "Lowest Percentage",
                f"{min(percentages)}%"
            )

        st.divider()

        st.subheader("Grade Distribution")

        grade_counts = {}

        for student in students:

            grade = student["grade"]

            grade_counts[grade] = grade_counts.get(grade, 0) + 1

        st.bar_chart(grade_counts)

        st.subheader("Student Performance")

        st.dataframe(
            [
                {
                    "Student": s["name"],
                    "Percentage": s["percentage"],
                    "Grade": s["grade"],
                    "Result": (
                        "Pass" if s["percentage"] >= 40 else "Fail"
                    )
                }
                for s in students
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Add student records to generate performance reports."
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "<center>🎓 Student Management System | "
    "Created with Python and Streamlit</center>",
    unsafe_allow_html=True
)
