import sqlite3
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

import pandas as pd
import streamlit as st

from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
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
    page_title="Students | Smart Teacher Assistant",
    page_icon="S",
    layout="wide",
)

create_tables()


# =========================================================
# GLOBAL THEME
# =========================================================

theme = st.session_state.get("dashboard_theme", "Light")

if theme == "Dark":
    BG = "#0E1117"
    CARD = "#171B24"
    TEXT = "#F1F5F9"
    MUTED = "#A0AEC0"
    BORDER = "#303846"
else:
    BG = "#F7F8FA"
    CARD = "#FFFFFF"
    TEXT = "#172033"
    MUTED = "#64748B"
    BORDER = "#E2E8F0"


# =========================================================
# COMPLETE PAGE UI STYLING
# =========================================================

st.markdown(
    f"""
    <style>
    :root {{
        --bg: {BG};
        --card: {CARD};
        --text: {TEXT};
        --muted: {MUTED};
        --border: {BORDER};
        --primary: #3B82F6;
    }}

    .stApp {{
        background: var(--bg);
        color: var(--text);
    }}

    .main .block-container {{
        max-width: 1500px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }}

    [data-testid="stHeader"] {{
        background: var(--bg);
    }}

    [data-testid="stSidebar"] {{
        background: var(--card);
        border-right: 1px solid var(--border);
    }}

    [data-testid="stSidebar"] * {{
        color: var(--text);
    }}

    h1, h2, h3, h4, h5, p, label {{
        color: var(--text);
    }}

    .page-header {{
        background: linear-gradient(120deg, {CARD}, {BG});
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 28px 30px;
        margin-bottom: 25px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.04);
    }}

    .page-header h1 {{
        font-size: 29px;
        font-weight: 800;
        margin: 0 0 8px 0;
        color: var(--text);
    }}

    .page-header p {{
        font-size: 14px;
        margin: 0;
        color: var(--muted);
    }}

    .section-description {{
        color: var(--muted) !important;
        font-size: 13px;
        margin-top: -5px;
        margin-bottom: 18px;
    }}

    /* SUMMARY CARDS */

    .summary-card {{
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 20px;
        min-height: 135px;
        box-shadow: 0 4px 14px rgba(0,0,0,0.04);
        transition: all 0.2s ease;
    }}

    .summary-card:hover {{
        transform: translateY(-3px);
        border-color: var(--primary);
        box-shadow: 0 7px 20px rgba(59,130,246,0.10);
    }}

    .summary-label {{
        color: var(--muted);
        font-size: 13px;
        font-weight: 650;
        margin-bottom: 13px;
    }}

    .summary-value {{
        color: var(--text);
        font-size: 30px;
        font-weight: 800;
        line-height: 1.2;
    }}

    .summary-caption {{
        color: var(--muted);
        font-size: 11px;
        margin-top: 9px;
    }}

    /* NAVIGATION TABS */

    div[data-testid="stTabs"] {{
        margin-top: 22px;
    }}

    div[data-testid="stTabs"] [role="tablist"] {{
        display: flex;
        gap: 8px;
        border-bottom: 1px solid var(--border);
        padding: 8px 5px;
        background: var(--card);
        border-radius: 13px 13px 0 0;
    }}

    div[data-testid="stTabs"] button {{
        border-radius: 9px;
        padding: 11px 17px;
        font-size: 13px;
        font-weight: 650;
        color: var(--muted);
        transition: all 0.2s ease;
    }}

    div[data-testid="stTabs"] button:hover {{
        background: rgba(59,130,246,0.10);
        color: var(--primary);
    }}

    div[data-testid="stTabs"] button[aria-selected="true"] {{
        background: var(--primary);
        color: white;
    }}

    /* INPUTS */

    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stTimeInput input,
    .stTextArea textarea {{
        background: var(--card) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 9px !important;
        min-height: 43px;
    }}

    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {{
        color: var(--muted) !important;
        opacity: 0.8;
    }}

    div[data-baseweb="select"] > div {{
        background: var(--card) !important;
        color: var(--text) !important;
        border-color: var(--border) !important;
        border-radius: 9px !important;
    }}

    div[data-baseweb="select"] span {{
        color: var(--text) !important;
    }}

    /* FORMS */

    div[data-testid="stForm"] {{
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 23px;
    }}

    /* BUTTONS */

    .stButton > button,
    .stDownloadButton > button,
    .stFormSubmitButton > button {{
        border-radius: 9px;
        min-height: 42px;
        font-weight: 650;
        transition: all 0.2s ease;
    }}

    .stButton > button:hover,
    .stDownloadButton > button:hover {{
        border-color: var(--primary);
        color: var(--primary);
    }}

    /* CSV UPLOAD */

    [data-testid="stFileUploader"] {{
        background: var(--card);
        border: 1px dashed var(--primary);
        border-radius: 13px;
        padding: 15px;
    }}

    [data-testid="stFileUploader"] section {{
        background: transparent;
    }}

    /* METRICS */

    div[data-testid="stMetric"] {{
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 13px;
        padding: 17px;
    }}

    div[data-testid="stMetricLabel"] {{
        color: var(--muted) !important;
    }}

    div[data-testid="stMetricValue"] {{
        color: var(--text) !important;
        font-weight: 800;
    }}

    /* TABLES */

    div[data-testid="stDataFrame"] {{
        border: 1px solid var(--border);
        border-radius: 12px;
        overflow: hidden;
    }}

    /* EXPANDERS */

    [data-testid="stExpander"] {{
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 12px;
    }}

    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background: var(--card);
        border-color: var(--border);
        border-radius: 13px;
    }}

    /* PROFILE */

    .profile-heading {{
        color: var(--text);
        font-size: 24px;
        font-weight: 800;
        margin-bottom: 5px;
    }}

    .profile-subtitle {{
        color: var(--muted);
        font-size: 13px;
    }}

    [data-testid="stCaptionContainer"] {{
        color: var(--muted);
    }}

    hr {{
        border-color: var(--border);
    }}

    @media (max-width: 768px) {{
        .page-header {{
            padding: 20px;
        }}

        .page-header h1 {{
            font-size: 23px;
        }}

        .summary-card {{
            min-height: 115px;
            padding: 15px;
        }}

        .summary-value {{
            font-size: 24px;
        }}

        div[data-testid="stTabs"] [role="tablist"] {{
            flex-wrap: wrap;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_students():
    data = student_service.get_all_students()

    if data is None:
        return pd.DataFrame()

    if isinstance(data, pd.DataFrame):
        return data.copy()

    return pd.DataFrame(data)


def normalize_results(data):
    if data is None:
        return pd.DataFrame()

    data = data.copy()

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

    if "marks" in data.columns:
        data["marks"] = pd.to_numeric(
            data["marks"],
            errors="coerce",
        )

    if "total" in data.columns:
        data["total"] = pd.to_numeric(
            data["total"],
            errors="coerce",
        )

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
    return normalize_results(student_service.get_results())


def safe_value(value):
    if value is None:
        return "N/A"

    try:
        if pd.isna(value):
            return "N/A"
    except (TypeError, ValueError):
        pass

    return str(value).strip() or "N/A"


def pdf_text(value):
    return escape(safe_value(value))


def calculate_performance(student_results):
    if student_results.empty:
        return {
            "obtained": 0,
            "total": 0,
            "percentage": 0,
            "subjects": 0,
        }

    if "marks" not in student_results.columns:
        return {
            "obtained": 0,
            "total": 0,
            "percentage": 0,
            "subjects": len(student_results),
        }

    marks = pd.to_numeric(
        student_results["marks"],
        errors="coerce",
    )

    obtained = marks.sum()

    if "total" in student_results.columns:
        totals = pd.to_numeric(
            student_results["total"],
            errors="coerce",
        )

        total = totals.sum(min_count=1)

        if pd.notna(total) and total > 0:
            percentage = obtained / total * 100
        else:
            total = 0
            percentage = 0

    else:
        total = 0
        percentage = pd.to_numeric(
            student_results["percentage"],
            errors="coerce",
        ).mean()

    return {
        "obtained": obtained,
        "total": total,
        "percentage": percentage,
        "subjects": len(student_results),
    }


# =========================================================
# PDF MARKSHEET GENERATOR
# =========================================================

def generate_pdf_report(student_info, student_results, report_month):

    buffer = BytesIO()
    page_width, page_height = A4

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=17 * mm,
        bottomMargin=22 * mm,
        title="Student Academic Marksheet",
        author="Smart Teacher Assistant",
    )

    styles = getSampleStyleSheet()

    navy = colors.HexColor("#1F2937")
    dark_gray = colors.HexColor("#374151")
    gray = colors.HexColor("#6B7280")
    border = colors.HexColor("#D1D5DB")
    light_gray = colors.HexColor("#F3F4F6")
    white = colors.white

    title_style = ParagraphStyle(
        "MarksheetTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=21,
        alignment=TA_CENTER,
        textColor=navy,
        spaceAfter=4,
    )

    subtitle_style = ParagraphStyle(
        "MarksheetSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        alignment=TA_CENTER,
        textColor=gray,
    )

    section_style = ParagraphStyle(
        "MarksheetSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        textColor=navy,
        spaceBefore=13,
        spaceAfter=7,
    )

    normal_style = ParagraphStyle(
        "MarksheetNormal",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=dark_gray,
    )

    story = []
    performance = calculate_performance(student_results)

    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph("STUDENT ACADEMIC MARKSHEET", title_style)
    )
    story.append(
        Paragraph("ACADEMIC PERFORMANCE RECORD", subtitle_style)
    )
    story.append(Spacer(1, 3 * mm))

    heading_info = [[
        Paragraph(
            f"<b>Report Period:</b> {pdf_text(report_month)}",
            normal_style,
        ),
        Paragraph(
            f"<b>Issue Date:</b> {datetime.now().strftime('%d %B %Y')}",
            ParagraphStyle(
                "IssueDate",
                parent=normal_style,
                alignment=TA_RIGHT,
            ),
        ),
    ]]

    heading_table = Table(
        heading_info,
        colWidths=[90 * mm, 90 * mm],
    )

    heading_table.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), 1, navy),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(heading_table)

    story.append(
        Paragraph("STUDENT INFORMATION", section_style)
    )

    details = [
        [
            Paragraph("<b>Student Name</b>", normal_style),
            Paragraph(pdf_text(student_info.get("name")), normal_style),
            Paragraph("<b>Roll Number</b>", normal_style),
            Paragraph(pdf_text(student_info.get("roll_no")), normal_style),
        ],
        [
            Paragraph("<b>Class</b>", normal_style),
            Paragraph(pdf_text(student_info.get("class_name")), normal_style),
            Paragraph("<b>Email</b>", normal_style),
            Paragraph(pdf_text(student_info.get("email")), normal_style),
        ],
    ]

    details_table = Table(
        details,
        colWidths=[28 * mm, 62 * mm, 28 * mm, 62 * mm],
    )

    details_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), light_gray),
        ("BACKGROUND", (2, 0), (2, -1), light_gray),
        ("GRID", (0, 0), (-1, -1), 0.5, border),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))

    story.append(details_table)

    story.append(
        Paragraph("SUBJECT-WISE ACADEMIC RESULTS", section_style)
    )

    table_data = [[
        "S. No.",
        "Subject",
        "Marks Obtained",
        "Total Marks",
        "Percentage",
    ]]

    if student_results.empty:
        table_data.append([
            "-", "No examination records available", "-", "-", "-"
        ])
    else:
        for index, (_, row) in enumerate(
            student_results.iterrows(),
            start=1,
        ):
            marks = pd.to_numeric(
                row.get("marks", pd.NA),
                errors="coerce",
            )

            total = pd.to_numeric(
                row.get("total", pd.NA),
                errors="coerce",
            )

            percentage = pd.to_numeric(
                row.get("percentage", pd.NA),
                errors="coerce",
            )

            if pd.notna(marks) and pd.notna(total) and total > 0:
                percentage = marks / total * 100

            table_data.append([
                str(index),
                Paragraph(
                    pdf_text(row.get("subject", "N/A")),
                    normal_style,
                ),
                f"{marks:.1f}" if pd.notna(marks) else "N/A",
                f"{total:.1f}" if pd.notna(total) else "N/A",
                f"{percentage:.1f}%" if pd.notna(percentage) else "N/A",
            ])

    if not student_results.empty and performance["total"] > 0:
        table_data.append([
            "",
            "OVERALL RESULT",
            f"{performance['obtained']:.1f}",
            f"{performance['total']:.1f}",
            f"{performance['percentage']:.1f}%",
        ])

    marks_table = Table(
        table_data,
        colWidths=[17 * mm, 62 * mm, 34 * mm, 34 * mm, 33 * mm],
        repeatRows=1,
    )

    marks_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("TEXTCOLOR", (0, 1), (-1, -1), dark_gray),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("ALIGN", (2, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, border),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))

    if not student_results.empty and performance["total"] > 0:
        marks_table.setStyle(TableStyle([
            ("BACKGROUND", (0, -1), (-1, -1), light_gray),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("TEXTCOLOR", (0, -1), (-1, -1), navy),
            ("LINEABOVE", (0, -1), (-1, -1), 1, navy),
        ]))

    story.append(marks_table)

    story.append(
        Paragraph("RESULT SUMMARY", section_style)
    )

    percentage_text = (
        f"{performance['percentage']:.1f}%"
        if performance["subjects"] else "N/A"
    )

    obtained_text = (
        f"{performance['obtained']:.1f}"
        if performance["subjects"] else "N/A"
    )

    total_text = (
        f"{performance['total']:.1f}"
        if performance["total"] else "N/A"
    )

    summary_data = [
        [
            Paragraph("<b>Obtained Marks</b>", normal_style),
            Paragraph("<b>Total Marks</b>", normal_style),
            Paragraph("<b>Overall Percentage</b>", normal_style),
            Paragraph("<b>Subjects</b>", normal_style),
        ],
        [
            obtained_text,
            total_text,
            percentage_text,
            str(performance["subjects"]),
        ],
    ]

    summary_table = Table(
        summary_data,
        colWidths=[45 * mm] * 4,
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), light_gray),
        ("TEXTCOLOR", (0, 0), (-1, -1), navy),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 1), (-1, 1), 11),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, border),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))

    story.append(summary_table)
    story.append(Spacer(1, 25 * mm))

    signature_data = [[
        Paragraph(
            "_________________________<br/><b>Class Teacher</b>",
            ParagraphStyle(
                "TeacherSignature",
                parent=normal_style,
                alignment=TA_CENTER,
            ),
        ),
        Paragraph(
            "_________________________<br/>"
            "<b>Principal / Authorized Signatory</b>",
            ParagraphStyle(
                "PrincipalSignature",
                parent=normal_style,
                alignment=TA_CENTER,
            ),
        ),
    ]]

    signature_table = Table(
        signature_data,
        colWidths=[90 * mm, 90 * mm],
    )

    signature_table.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))

    story.append(signature_table)

    generated_time = datetime.now().strftime(
        "%d %B %Y, %I:%M %p"
    )

    def draw_footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(border)
        canvas.setLineWidth(0.5)

        canvas.line(
            15 * mm,
            15 * mm,
            page_width - 15 * mm,
            15 * mm,
        )

        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(gray)

        canvas.drawString(
            15 * mm,
            10 * mm,
            f"Generated: {generated_time}",
        )

        canvas.drawRightString(
            page_width - 15 * mm,
            10 * mm,
            f"Page {doc.page}",
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=draw_footer,
        onLaterPages=draw_footer,
    )

    buffer.seek(0)
    return buffer.getvalue()    
# =========================================================
# LOAD DATA
# =========================================================

try:
    students = get_students()
    results = get_results()

except Exception as error:
    st.error(f"Unable to load student records: {error}")
    st.stop()

total_students = len(students)
total_results = len(results)

average_performance = (
    pd.to_numeric(results["percentage"], errors="coerce").mean()
    if not results.empty and "percentage" in results.columns
    else 0
)

if pd.isna(average_performance):
    average_performance = 0

total_classes = (
    students["class_name"].nunique()
    if not students.empty and "class_name" in students.columns
    else 0
)


# =========================================================
# PAGE HEADER
# =========================================================

st.markdown(
    """
    <div class="page-header">
        <h1>Students & Academic Records</h1>
        <p>
            Manage student information, examination marks,
            academic performance and student reports.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# ACADEMIC OVERVIEW
# =========================================================

st.subheader("Academic Overview")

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

    st.subheader("Student Directory")

    st.markdown(
        '<p class="section-description">'
        'Search and manage registered students.'
        '</p>',
        unsafe_allow_html=True,
    )

    if students.empty:
        st.info("No students registered yet.")

    else:
        search = st.text_input(
            "Search students",
            placeholder="Search by name, roll number or class...",
            key="directory_search",
        )

        filtered = students.copy()

        searchable_columns = [
            column
            for column in ["name", "roll_no", "class_name"]
            if column in filtered.columns
        ]

        if search.strip() and searchable_columns:
            mask = pd.Series(False, index=filtered.index)

            for column in searchable_columns:
                mask |= filtered[column].astype(str).str.contains(
                    search,
                    case=False,
                    na=False,
                )

            filtered = filtered[mask]

        st.caption(
            f"Showing {len(filtered)} of {total_students} students"
        )

        st.dataframe(
            filtered,
            hide_index=True,
            width="stretch",
            height=350,
            column_config={
                "roll_no": st.column_config.TextColumn("Roll Number"),
                "name": st.column_config.TextColumn("Student Name"),
                "class_name": st.column_config.TextColumn("Class"),
                "email": st.column_config.TextColumn("Email"),
            },
        )

        with st.expander("Delete Student"):

            if "roll_no" in students.columns:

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
                            st.warning("Please confirm before deleting.")

                        else:
                            try:
                                student_service.delete_student(
                                    roll_to_delete
                                )

                                st.success(
                                    f"Student {roll_to_delete} deleted successfully."
                                )

                                st.rerun()

                            except Exception as error:
                                st.error(
                                    f"Unable to delete student: {error}"
                                )


# =========================================================
# 2. STUDENT PROFILES
# =========================================================

with tab_profile:

    st.subheader("Student Profile")

    st.markdown(
        '<p class="section-description">'
        'View student details, subject results and download an academic marksheet.'
        '</p>',
        unsafe_allow_html=True,
    )

    if students.empty:
        st.info("Add students to access their profiles.")

    elif not {"roll_no", "name"}.issubset(students.columns):
        st.error("Student records must contain roll_no and name columns.")

    else:

        search_col, select_col = st.columns([1, 2])

        search_query = search_col.text_input(
            "Find student",
            placeholder="Search name or roll number",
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
            st.warning("No matching students found.")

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

            selected_roll = selected.split(" - ", 1)[0]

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
                    results["name"].astype(str)
                    == str(student_info["name"])
                ].copy()

            else:
                student_results = results.iloc[0:0].copy()

            performance = calculate_performance(student_results)

            st.divider()

            st.markdown(
                f"""
                <div class="profile-heading">
                    {escape(str(student_info.get("name", "Student")))}
                </div>
                <div class="profile-subtitle">
                    Roll Number: {escape(str(student_info.get("roll_no", "N/A")))}
                    &nbsp; | &nbsp;
                    Class: {escape(str(student_info.get("class_name", "N/A")))}
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.write("")

            p1, p2, p3, p4 = st.columns(4)

            p1.metric(
                "Obtained Marks",
                (
                    f"{performance['obtained']:.1f}"
                    if performance["subjects"]
                    else "N/A"
                ),
            )

            p2.metric(
                "Total Marks",
                (
                    f"{performance['total']:.1f}"
                    if performance["total"]
                    else "N/A"
                ),
            )

            p3.metric(
                "Overall Percentage",
                (
                    f"{performance['percentage']:.1f}%"
                    if performance["subjects"]
                    else "N/A"
                ),
            )

            p4.metric(
                "Subjects",
                performance["subjects"],
            )

            st.divider()

            if student_results.empty:
                st.info("No examination records found for this student.")

            else:

                left, right = st.columns([1.3, 1])

                with left:

                    st.markdown("#### Subject Results")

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
                            "subject": st.column_config.TextColumn("Subject"),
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

                    st.markdown("#### Performance")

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
                                height=260,
                            )
                        else:
                            st.info("No valid performance data available.")

                    else:
                        st.info(
                            "Subject or percentage data is unavailable."
                        )

            # -------------------------------------------------
            # PDF MARKSHEET
            # -------------------------------------------------

            st.divider()

            st.subheader("Academic Marksheet")

            st.markdown(
                '<p class="section-description">'
                'Generate a formal student academic result document.'
                '</p>',
                unsafe_allow_html=True,
            )

            report_month = st.selectbox(
                "Report Period",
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
                key="report_month",
            )

            pdf_data = generate_pdf_report(
                student_info,
                student_results,
                report_month,
            )

            st.download_button(
                "Download Academic Marksheet (PDF)",
                data=pdf_data,
                file_name=f"{selected_roll}_{report_month}_Marksheet.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )


# =========================================================
# 3. ADD STUDENT
# =========================================================

with tab_add:

    st.subheader("Register Student")

    st.markdown(
        '<p class="section-description">'
        'Add a new student to the academic database.'
        '</p>',
        unsafe_allow_html=True,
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
            use_container_width=True,
        )

        if submitted:

            if not roll_no.strip() or not name.strip():
                st.error("Roll number and student name are required.")

            else:

                try:
                    student_service.add_student(
                        roll_no.strip(),
                        name.strip(),
                        class_name.strip(),
                        email.strip(),
                    )

                    st.success(
                        f"{name.strip()} registered successfully."
                    )

                    st.rerun()

                except sqlite3.IntegrityError:
                    st.error(
                        f"Roll number {roll_no} already exists."
                    )

                except Exception as error:
                    st.error(
                        f"Unable to register student: {error}"
                    )


# =========================================================
# 4. IMPORT STUDENTS FROM CSV
# =========================================================

with tab_import:

    st.subheader("Import Students")

    st.markdown(
        '<p class="section-description">'
        'Register multiple students using a CSV file.'
        '</p>',
        unsafe_allow_html=True,
    )

    st.info(
        "Required columns: roll_no, name, class_name, email"
    )

    uploaded_file = st.file_uploader(
        "Choose CSV File",
        type=["csv"],
        key="student_csv_upload",
    )

    if uploaded_file:

        try:
            preview = pd.read_csv(uploaded_file)

            st.markdown("#### Import Preview")

            st.dataframe(
                preview.head(10),
                hide_index=True,
                width="stretch",
            )

            st.caption(
                f"Total records in file: {len(preview)}"
            )

            missing_columns = {
                "roll_no",
                "name",
                "class_name",
                "email",
            } - set(preview.columns)

            if missing_columns:

                st.error(
                    "Missing required columns: "
                    + ", ".join(sorted(missing_columns))
                )

            else:

                if st.button(
                    "Import Students",
                    type="primary",
                    use_container_width=True,
                ):

                    uploaded_file.seek(0)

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
                            f"Unable to import students: {error}"
                        )

        except Exception as error:
            st.error(
                f"Unable to read CSV file: {error}"
            )


# =========================================================
# 5. MANAGE MARKS
# =========================================================

with tab_results:

    st.subheader("Examination & Marks")

    st.markdown(
        '<p class="section-description">'
        'Record examination results and review subject-wise marks.'
        '</p>',
        unsafe_allow_html=True,
    )

    current_students = get_students()

    if current_students.empty:

        st.info(
            "Register students before adding examination results."
        )

    elif not {"roll_no", "name"}.issubset(current_students.columns):

        st.error(
            "Student records must contain roll_no and name columns."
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
                use_container_width=True,
            )

            if submitted:

                if not subject.strip():
                    st.error("Please enter a subject name.")

                elif marks > total:
                    st.error(
                        "Obtained marks cannot exceed total marks."
                    )

                else:

                    selected_roll = student.split(" - ", 1)[0]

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

    st.markdown("#### Examination Records")

    current_results = get_results()

    if current_results.empty:

        st.info("No examination records available.")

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
    "Smart Teacher Assistant | Student & Academic Management"
)