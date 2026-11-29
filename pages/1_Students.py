import sqlite3

import streamlit as st

import student_service
from database import create_tables

st.set_page_config(page_title="Students", page_icon="👩‍🎓")
create_tables()
st.title("👩‍🎓 Students")

tab_list, tab_add, tab_import, tab_results = st.tabs(
    ["📋 All students", "➕ Add student", "📥 Import CSV", "📝 Marks"]
)

# ---------- 1. List all students -------------------------------------------
with tab_list:
    students = student_service.get_all_students()
    if students.empty:
        st.info("No students yet. Add one or import a CSV.")
    else:
        st.dataframe(students, hide_index=True)

        to_delete = st.selectbox("Delete a student", [""] + students["roll_no"].tolist())
        if to_delete and st.button("Delete", type="primary"):
            student_service.delete_student(to_delete)
            st.success(f"Deleted {to_delete}")
            st.rerun()

# ---------- 2. Add one student ---------------------------------------------
with tab_add:
    with st.form("add_student", clear_on_submit=True):
        roll_no = st.text_input("Roll number", placeholder="R009")
        name = st.text_input("Full name")
        class_name = st.text_input("Class", value="Grade 8-A")
        email = st.text_input("Email (optional)")

        if st.form_submit_button("Save student"):
            if not roll_no.strip() or not name.strip():
                st.error("Roll number and name are required.")
            else:
                try:
                    student_service.add_student(roll_no, name, class_name, email)
                    st.success(f"Added {name}")
                except sqlite3.IntegrityError:  # PRIMARY KEY stops duplicates
                    st.error(f"Roll number {roll_no} already exists.")

# ---------- 3. Import many students from a CSV -----------------------------
with tab_import:
    st.write("The CSV needs these columns: `roll_no, name, class_name, email`")
    csv_file = st.file_uploader("Upload CSV", type="csv")

    if csv_file and st.button("Import"):
        try:
            added = student_service.import_students_from_csv(csv_file)
            st.success(f"Imported {added} new students.")
        except ValueError as error:
            st.error(str(error))

# ---------- 4. Marks --------------------------------------------------------
with tab_results:
    students = student_service.get_all_students()
    if students.empty:
        st.info("Add students first.")
    else:
        with st.form("add_result", clear_on_submit=True):
            col1, col2, col3, col4 = st.columns(4)
            student = col1.selectbox("Student", students["roll_no"] + " - " + students["name"])
            subject = col2.text_input("Subject", value="Math")
            marks = col3.number_input("Marks", min_value=0.0, value=50.0)
            total = col4.number_input("Total marks", min_value=1.0, value=100.0)

            if st.form_submit_button("Save marks"):
                if marks > total:
                    st.error("Marks cannot be more than total marks.")
                else:
                    roll_no = student.split(" - ")[0]  # "R001 - Ali Raza" -> "R001"
                    student_service.add_result(roll_no, subject, marks, total)
                    st.success("Saved.")

        results = student_service.get_results()
        if not results.empty:
            st.dataframe(results, hide_index=True)
            st.write("**Average percentage of each student**")
            st.bar_chart(results.groupby("name")["percentage"].mean())
