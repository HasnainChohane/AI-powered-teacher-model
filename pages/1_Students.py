
import sqlite3
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

import pandas as pd
import streamlit as st

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

import student_service
from database import create_tables


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Students | Academic Management",
    page_icon="S",
    layout="wide",
)

create_tables()


# =========================================================
# CUSTOM UI
# =========================================================

st.markdown("""
<style>
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2rem;
    }

    .page-heading {
        font-size: 30px;
        font-weight: 750;
        letter-spacing: -1px;
        margin-bottom: 3px;
    }

    .page-subtitle {
        color: #84909f;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .section-heading {
        font-size: 19px;
        font-weight: 700;
        margin: 12px 0;
    }

    div[data-testid="stMetric"] {
        background: var(--secondary-background-color);
        padding: 18px;
        border: 1px solid var(--border-color);
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        font-size: 13px;
    }

    div[data-testid="stMetricValue"] {
        font-size: 27px;
        font-weight: 700;
    }

    div[data-testid="stForm"] {
        border-radius: 12px;
        border: 1px solid var(--border-color);
        padding: 22px;
    }

    div[data-testid="stTabs"] button {
        font-weight: 600;
    }

    div[data-testid="stDataFrame"] {
        border-radius: 10px;
    }

    .info-text {
        color: #84909f;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="page-heading">Students & Academic Records</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="page-subtitle">'
    'Manage student information, academic performance, '
    'examination marks and student reports.'
    '</div>',
    unsafe_allow_html=True,
)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_students():
    data = student_service.get_all_students()

    if data is None:
        return pd.DataFrame()

    return data.copy()


def normalize_results(data):
    """
    Standardize result columns so the dashboard and PDF
    work with different database column names.
    """

    if data is None:
        return pd.DataFrame()

    data = data.copy()

    # Find the total marks column.
    total_aliases = [
        "total",
        "total_marks",
        "max_marks",
        "full_marks",
        "maximum_marks",
        "total_score",
    ]

    if "total" not in data.columns:
        for column in total_aliases:
            if column in data.columns:
                data["total"] = data[column]
                break

    # Convert marks to numeric values.
    if "marks" in data.columns:
        data["marks"] = pd.to_numeric(
            data["marks"],
            errors="coerce",
        )

    # Convert total marks to numeric values.
    if "total" in data.columns:
        data["total"] = pd.to_numeric(
            data["total"],
            errors="coerce",
        )

    # Calculate percentage if it does not exist.
    if "percentage" not in data.columns:

        if "marks" in data.columns and "total" in data.columns:

            valid_total = data["total"].where(data["total"] != 0)

            data["percentage"] = (
                data["marks"] / valid_total
            ) * 100

        else:
            data["percentage"] = 0

    data["percentage"] = pd.to_numeric(
        data["percentage"],
        errors="coerce",
    ).fillna(0)

    return data


def get_results():
    return normalize_results(
        student_service.get_results()
    )


def safe_pdf_text(value):
    """Escape text before placing it inside a PDF paragraph."""

    if value is None or pd.isna(value):
        return "N/A"

    return escape(str(value))


def generate_pdf_report(student_info, student_results, report_month):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    styles = getSampleStyleSheet()

    # PDF title style.
    title_style = styles["Title"]
    title_style.textColor = colors.HexColor("#233755")
    title_style.fontSize = 17
    title_style.leading = 22
    title_style.spaceAfter = 5

    # Section heading style.
    heading_style = styles["Heading2"]
    heading_style.textColor = colors.HexColor("#233755")
    heading_style.fontSize = 12
    heading_style.spaceBefore = 12
    heading_style.spaceAfter = 8

    # Normal text style.
    normal_style = styles["BodyText"]
    normal_style.fontSize = 9
    normal_style.leading = 13

    story = []

    # -----------------------------------------------------
    # REPORT HEADER
    # -----------------------------------------------------

    story.append(
        Paragraph(
            "STUDENT ACADEMIC REPORT",
            title_style,
        )
    )

    story.append(
        Paragraph(
            f"Report Period: {safe_pdf_text(report_month)}",
            normal_style,
        )
    )

    story.append(Spacer(1, 8 * mm))

    # -----------------------------------------------------
    # STUDENT INFORMATION
    # -----------------------------------------------------

    story.append(
        Paragraph(
            "STUDENT INFORMATION",
            heading_style,
        )
    )

    details = [
        [
            "Student Name",
            safe_pdf_text(student_info.get("name", "N/A")),
        ],
        [
            "Roll Number",
            safe_pdf_text(student_info.get("roll_no", "N/A")),
        ],
        [
            "Class",
            safe_pdf_text(student_info.get("class_name", "N/A")),
        ],
        [
            "Email",
            safe_pdf_text(student_info.get("email", "N/A")),
        ],
    ]

    info_table = Table(
        details,
        colWidths=[45 * mm, 140 * mm],
    )

    info_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.HexColor("#F0F3F7"),
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, -1),
                colors.HexColor("#263445"),
            ),
            (
                "FONTNAME",
                (0, 0),
                (0, -1),
                "Helvetica-Bold",
            ),
            (
                "FONTNAME",
                (1, 0),
                (1, -1),
                "Helvetica",
            ),
            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                9,
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#D5DCE5"),
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE",
            ),
            (
                "LEFTPADDING",
                (0, 0),
                (-1, -1),
                8,
            ),
            (
                "RIGHTPADDING",
                (0, 0),
                (-1, -1),
                8,
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                7,
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                7,
            ),
        ])
    )

    story.append(info_table)
    story.append(Spacer(1, 8 * mm))

    # -----------------------------------------------------
    # ACADEMIC PERFORMANCE
    # -----------------------------------------------------

    story.append(
        Paragraph(
            "ACADEMIC PERFORMANCE",
            heading_style,
        )
    )

    if student_results.empty:

        story.append(
            Paragraph(
                "No examination records available.",
                normal_style,
            )
        )

    else:

        table_data = [
            [
                "Subject",
                "Obtained",
                "Total",
                "Percentage",
            ]
        ]

        for _, row in student_results.iterrows():

            subject = safe_pdf_text(
                row.get("subject", "N/A")
            )

            marks = pd.to_numeric(
                row.get("marks", 0),
                errors="coerce",
            )

            total = pd.to_numeric(
                row.get("total", pd.NA),
                errors="coerce",
            )

            percentage = pd.to_numeric(
                row.get("percentage", 0),
                errors="coerce",
            )

            marks_text = (
                f"{marks:.1f}"
                if pd.notna(marks)
                else "N/A"
            )

            total_text = (
                f"{total:.1f}"
                if pd.notna(total)
                else "N/A"
            )

            percentage_text = (
                f"{percentage:.1f}%"
                if pd.notna(percentage)
                else "N/A"
            )

            table_data.append([
                Paragraph(subject, normal_style),
                marks_text,
                total_text,
                percentage_text,
            ])

        # Overall marks.
        has_total = "total" in student_results.columns

        if has_total and "marks" in student_results.columns:

            obtained = pd.to_numeric(
                student_results["marks"],
                errors="coerce",
            ).sum()

            maximum = pd.to_numeric(
                student_results["total"],
                errors="coerce",
            ).sum(min_count=1)

            if pd.notna(maximum) and maximum > 0:

                overall_percentage = (
                    obtained / maximum
                ) * 100

                table_data.append([
                    "OVERALL TOTAL",
                    f"{obtained:.1f}",
                    f"{maximum:.1f}",
                    f"{overall_percentage:.1f}%",
                ])

        results_table = Table(
            table_data,
            colWidths=[
                65 * mm,
                35 * mm,
                35 * mm,
                50 * mm,
            ],
            repeatRows=1,
        )

        results_table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#233755"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "FONTNAME",
                    (0, 1),
                    (-1, -1),
                    "Helvetica",
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "ALIGN",
                    (1, 1),
                    (-1, -1),
                    "CENTER",
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#D5DCE5"),
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
            ])
        )

        if table_data[-1][0] == "OVERALL TOTAL":

            results_table.setStyle(
                TableStyle([
                    (
                        "BACKGROUND",
                        (0, -1),
                        (-1, -1),
                        colors.HexColor("#EAF0F7"),
                    ),
                    (
                        "FONTNAME",
                        (0, -1),
                        (-1, -1),
                        "Helvetica-Bold",
                    ),
                ])
            )

        story.append(results_table)

    # -----------------------------------------------------
    # PDF FOOTER
    # -----------------------------------------------------

    story.append(Spacer(1, 12 * mm))

    generated_time = datetime.now().strftime(
        "%d %B %Y, %I:%M %p"
    )

    story.append(
        Paragraph(
            f"<font color='#78818D'>Generated: {generated_time}</font>",
            normal_style,
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# =========================================================
# LOAD DATA
# =========================================================

students = get_students()
results = get_results()

total_students = len(students)
total_results = len(results)

average_performance = (
    results["percentage"].mean()
    if not results.empty and "percentage" in results.columns
    else 0
)

total_classes = (
    students["class_name"].nunique()
    if not students.empty and "class_name" in students.columns
    else 0
)


# =========================================================
# DASHBOARD METRICS
# =========================================================

st.markdown("### Academic Overview")

m1, m2, m3, m4 = st.columns(4)

m1.metric("Total Students", total_students)
m2.metric("Examination Records", total_results)
m3.metric("Average Performance", f"{average_performance:.1f}%")
m4.metric("Active Classes", total_classes)

st.divider()


# =========================================================
# NAVIGATION TABS
# =========================================================

tab_list, tab_profile, tab_add, tab_import, tab_results = st.tabs([
    "All Students",
    "Student Profiles",
    "Add Student",
    "Import CSV",
    "Manage Marks",
])


# =========================================================
# 1. ALL STUDENTS
# =========================================================

with tab_list:

    st.markdown("### Student Directory")
    st.caption("View, search and manage registered students.")

    if students.empty:

        st.info("No students registered yet.")

    else:

        search = st.text_input(
            "Search students",
            placeholder="Search by name, roll number or class...",
            key="directory_search",
        )

        filtered = students.copy()

        if search.strip():

            mask = (
                filtered["name"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False,
                )
                |
                filtered["roll_no"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False,
                )
                |
                filtered["class_name"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False,
                )
            )

            filtered = filtered[mask]

        st.caption(
            f"Showing {len(filtered)} of {total_students} students"
        )

        st.dataframe(
            filtered,
            hide_index=True,
            width="stretch",
            height=380,
            column_config={
                "roll_no": st.column_config.TextColumn(
                    "Roll Number"
                ),
                "name": st.column_config.TextColumn(
                    "Student Name"
                ),
                "class_name": st.column_config.TextColumn(
                    "Class"
                ),
                "email": st.column_config.TextColumn(
                    "Email"
                ),
            },
        )

        st.divider()

        st.markdown("### Delete Student")

        with st.form("delete_student_form"):

            roll_to_delete = st.selectbox(
                "Select student",
                students["roll_no"].astype(str).tolist(),
            )

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this student."
            )

            delete_button = st.form_submit_button(
                "Delete Student",
                type="primary",
            )

            if delete_button:

                if not confirm_delete:

                    st.warning(
                        "Please confirm before deleting."
                    )

                else:

                    student_service.delete_student(
                        roll_to_delete
                    )

                    st.success(
                        f"Student {roll_to_delete} deleted."
                    )

                    st.rerun()


# =========================================================
# 2. STUDENT PROFILES
# =========================================================

with tab_profile:

    st.markdown("### Student Profile & Performance")

    st.caption(
        "Review student information and academic results."
    )

    if students.empty:

        st.info(
            "Add students to access their profiles."
        )

    else:

        search_col, select_col = st.columns([1, 2])

        search_query = search_col.text_input(
            "Search student",
            placeholder="Enter name or roll number",
            key="profile_search",
        )

        filtered = students.copy()

        if search_query.strip():

            mask = (
                filtered["name"].astype(str).str.contains(
                    search_query,
                    case=False,
                    na=False,
                )
                |
                filtered["roll_no"].astype(str).str.contains(
                    search_query,
                    case=False,
                    na=False,
                )
            )

            filtered = filtered[mask]

        if filtered.empty:

            st.warning(
                "No matching students found."
            )

        else:

            options = (
                filtered["roll_no"].astype(str)
                + " - "
                + filtered["name"].astype(str)
            ).tolist()

            selected = select_col.selectbox(
                "Select Student",
                options,
            )

            selected_roll = selected.split(" - ")[0]

            student_info = filtered[
                filtered["roll_no"].astype(str) == selected_roll
            ].iloc[0]

            if (
                not results.empty
                and "roll_no" in results.columns
            ):

                student_results = results[
                    results["roll_no"].astype(str) == selected_roll
                ].copy()

            elif (
                not results.empty
                and "name" in results.columns
            ):

                student_results = results[
                    results["name"] == student_info["name"]
                ].copy()

            else:

                student_results = results.iloc[0:0].copy()

            st.divider()

            st.markdown(
                f"### {student_info['name']}"
            )

            st.caption(
                f"Roll Number: {student_info['roll_no']} | "
                f"Class: {student_info['class_name']}"
            )

            p1, p2, p3, p4 = st.columns(4)

            p1.metric(
                "Roll Number",
                student_info["roll_no"],
            )

            p2.metric(
                "Class",
                student_info["class_name"],
            )

            p3.metric(
                "Email",
                student_info["email"] or "Not provided",
            )

            avg = (
                student_results["percentage"].mean()
                if not student_results.empty
                else 0
            )

            p4.metric(
                "Average Marks",
                (
                    f"{avg:.1f}%"
                    if not student_results.empty
                    else "N/A"
                ),
            )

            st.divider()

            if student_results.empty:

                st.info(
                    "No examination records found for this student."
                )

            else:

                left, right = st.columns([1.3, 1])

                with left:

                    st.markdown("#### Subject-wise Results")

                    result_columns = [
                        column
                        for column in [
                            "subject",
                            "marks",
                            "total",
                            "percentage",
                        ]
                        if column in student_results.columns
                    ]

                    st.dataframe(
                        student_results[result_columns],
                        hide_index=True,
                        width="stretch",
                        column_config={
                            "subject": st.column_config.TextColumn(
                                "Subject"
                            ),
                            "marks": st.column_config.NumberColumn(
                                "Obtained Marks",
                                format="%.1f",
                            ),
                            "total": st.column_config.NumberColumn(
                                "Total Marks",
                                format="%.1f",
                            ),
                            "percentage": st.column_config.ProgressColumn(
                                "Percentage",
                                format="%.1f%%",
                                min_value=0,
                                max_value=100,
                            ),
                        },
                    )

                with right:

                    st.markdown("#### Performance Breakdown")

                    if (
                        "subject" in student_results.columns
                        and "percentage" in student_results.columns
                    ):

                        chart_data = student_results[
                            ["subject", "percentage"]
                        ].copy()

                        chart_data["percentage"] = pd.to_numeric(
                            chart_data["percentage"],
                            errors="coerce",
                        )

                        chart_data = chart_data.dropna(
                            subset=["percentage"]
                        )

                        if not chart_data.empty:

                            st.bar_chart(
                                chart_data.set_index("subject"),
                                y="percentage",
                                height=280,
                            )

                        else:

                            st.info(
                                "No valid performance data available."
                            )

                    else:

                        st.info(
                            "Subject or percentage data is unavailable."
                        )

                st.divider()

            # -------------------------------------------------
            # PDF REPORT
            # -------------------------------------------------

            st.markdown("### Download Academic Report")

            report_month = st.selectbox(
                "Report Month",
                [
                    "January",
                    "February",
                    "March",
                    "April",
                    "May",
                    "June",
                    "July",
                    "August",
                    "September",
                    "October",
                    "November",
                    "December",
                ],
                index=datetime.now().month - 1,
            )

            pdf_data = generate_pdf_report(
                student_info,
                student_results,
                report_month,
            )

            st.download_button(
                "Download Student Report (PDF)",
                data=pdf_data,
                file_name=(
                    f"{selected_roll}_{report_month}_Report.pdf"
                ),
                mime="application/pdf",
                type="primary",
            )


# =========================================================
# 3. ADD STUDENT
# =========================================================

with tab_add:

    st.markdown("### Register New Student")

    st.caption(
        "Enter the student's information below."
    )

    with st.form(
        "add_student_form",
        clear_on_submit=True,
    ):

        col1, col2 = st.columns(2)

        roll_no = col1.text_input(
            "Roll Number *",
            placeholder="e.g. R009",
        )

        name = col2.text_input(
            "Full Name *",
            placeholder="Enter student name",
        )

        class_col, email_col = st.columns(2)

        class_name = class_col.text_input(
            "Class",
            placeholder="e.g. Grade 8-A",
            value="Grade 8-A",
        )

        email = email_col.text_input(
            "Email Address",
            placeholder="student@example.com",
        )

        submitted = st.form_submit_button(
            "Save Student",
            type="primary",
            width="stretch",
        )

        if submitted:

            if not roll_no.strip() or not name.strip():

                st.error(
                    "Roll number and student name are required."
                )

            else:

                try:

                    student_service.add_student(
                        roll_no.strip(),
                        name.strip(),
                        class_name.strip(),
                        email.strip(),
                    )

                    st.success(
                        f"{name} registered successfully."
                    )

                    st.rerun()

                except sqlite3.IntegrityError:

                    st.error(
                        f"Roll number {roll_no} already exists."
                    )


# =========================================================
# 4. IMPORT STUDENTS FROM CSV
# =========================================================

with tab_import:

    st.markdown("### Bulk Student Import")

    st.caption(
        "Upload a CSV file to register multiple students at once."
    )

    st.info(
        "Required columns: roll_no, name, class_name, email"
    )

    uploaded_file = st.file_uploader(
        "Choose CSV File",
        type=["csv"],
    )

    if uploaded_file:

        try:

            preview = pd.read_csv(uploaded_file)

            st.markdown("#### File Preview")

            st.dataframe(
                preview.head(10),
                hide_index=True,
                width="stretch",
            )

            st.caption(
                f"Total records in file: {len(preview)}"
            )

            uploaded_file.seek(0)

            if st.button(
                "Import Students",
                type="primary",
            ):

                try:

                    added = student_service.import_students_from_csv(
                        uploaded_file
                    )

                    st.success(
                        f"Successfully imported {added} students."
                    )

                    st.rerun()

                except (
                    ValueError,
                    sqlite3.IntegrityError,
                ) as error:

                    st.error(str(error))

        except Exception as error:

            st.error(
                f"Unable to read CSV file: {error}"
            )


# =========================================================
# 5. MANAGE MARKS
# =========================================================

with tab_results:

    st.markdown("### Examination & Marks Management")

    st.caption(
        "Record examination results and manage subject-wise marks."
    )

    current_students = get_students()

    if current_students.empty:

        st.info(
            "Register students before adding examination results."
        )

    else:

        with st.form(
            "add_result_form",
            clear_on_submit=True,
        ):

            col1, col2 = st.columns(2)

            student = col1.selectbox(
                "Select Student",
                (
                    current_students["roll_no"].astype(str)
                    + " - "
                    + current_students["name"].astype(str)
                ).tolist(),
            )

            subject = col2.text_input(
                "Subject",
                placeholder="e.g. Mathematics",
            )

            col3, col4 = st.columns(2)

            marks = col3.number_input(
                "Obtained Marks",
                min_value=0.0,
                value=50.0,
                step=1.0,
            )

            total = col4.number_input(
                "Total Marks",
                min_value=1.0,
                value=100.0,
                step=1.0,
            )

            submitted = st.form_submit_button(
                "Save Examination Result",
                type="primary",
                width="stretch",
            )

            if submitted:

                if not subject.strip():

                    st.error(
                        "Please enter a subject name."
                    )

                elif marks > total:

                    st.error(
                        "Obtained marks cannot exceed total marks."
                    )

                else:

                    selected_roll = student.split(" - ")[0]

                    try:

                        student_service.add_result(
                            selected_roll,
                            subject.strip(),
                            marks,
                            total,
                        )

                        st.success(
                            "Examination result saved successfully."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to save examination result: {error}"
                        )

    st.divider()

    st.markdown("### Examination Records")

    current_results = get_results()

    if current_results.empty:

        st.info(
            "No examination records available."
        )

    else:

        st.dataframe(
            current_results,
            hide_index=True,
            width="stretch",
            height=350,
            column_config={
                "percentage": st.column_config.ProgressColumn(
                    "Percentage",
                    format="%.1f%%",
                    min_value=0,
                    max_value=100,
                ),
                "marks": st.column_config.NumberColumn(
                    "Obtained Marks",
                    format="%.1f",
                ),
                "total": st.column_config.NumberColumn(
                    "Total Marks",
                    format="%.1f",
                ),
            },
        )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    f"Academic Management System | "
    f"Last refreshed: {datetime.now().strftime('%d %B %Y, %I:%M %p')}"
)
