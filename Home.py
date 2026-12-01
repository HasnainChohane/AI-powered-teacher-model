"""
Smart Teacher Assistant — PHASE 3: RAG + AI Agent (the complete app)
Run with: streamlit run Home.py
"""
from datetime import date
import pandas as pd
import streamlit as st

import config
from attendance_service import get_attendance_by_date
from database import create_tables
from llm import is_api_key_set
from notes_service import list_note_files
from sample_data import load_sample_data
from student_service import get_all_students

# Optional Plotly import for crisp Pie/Donut & Bar charts
try:
    import plotly.express as px
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

# ---------- Page Configuration ----------------------------------------------
st.set_page_config(
    page_title="Smart Teacher Assistant",
    layout="wide",
    initial_sidebar_state="expanded",
)

create_tables()

# ---------- Custom CSS Styling ----------------------------------------------
st.markdown(
    """
    <style>
    /* Hero Banner */
    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 60%, #2563EB 100%);
        padding: 2rem 2.2rem;
        border-radius: 14px;
        color: #FFFFFF;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
    }
    .hero-kicker {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: #93C5FD;
        font-weight: 700;
        margin-bottom: 0.35rem;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        margin: 0;
        line-height: 1.2;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        color: #E2E8F0;
        margin-top: 0.5rem;
    }

    /* Metric Cards */
    div[data-testid="stMetric"] {
        background-color: rgba(128, 128, 128, 0.05);
        border: 1px solid rgba(128, 128, 128, 0.18);
        padding: 1rem 1.2rem;
        border-radius: 10px;
        transition: border-color 0.2s ease, transform 0.2s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: #2563EB;
    }

    /* Feature Cards */
    .feature-card {
        background-color: rgba(128, 128, 128, 0.04);
        border: 1px solid rgba(128, 128, 128, 0.18);
        border-radius: 10px;
        padding: 1.15rem;
        margin-bottom: 0.5rem;
        min-height: 125px;
    }
    .feature-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.45rem;
    }
    .feature-title {
        font-size: 1.05rem;
        font-weight: 700;
    }
    .feature-desc {
        font-size: 0.88rem;
        opacity: 0.82;
        line-height: 1.45;
    }
    .badge-rag {
        background-color: #059669;
        color: #FFFFFF;
        font-size: 0.68rem;
        padding: 2px 8px;
        border-radius: 4px;
        font-weight: 700;
        letter-spacing: 0.05em;
    }
    .badge-agent {
        background-color: #2563EB;
        color: #FFFFFF;
        font-size: 0.68rem;
        padding: 2px 8px;
        border-radius: 4px;
        font-weight: 700;
        letter-spacing: 0.05em;
    }
    .badge-core {
        background-color: rgba(128, 128, 128, 0.2);
        font-size: 0.68rem;
        padding: 2px 8px;
        border-radius: 4px;
        font-weight: 600;
        letter-spacing: 0.05em;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Hero Header -----------------------------------------------------
st.markdown(
    f"""
    <div class="hero-box">
        <div class="hero-kicker">Phase 3 Complete Edition &bull; RAG &amp; Agentic Architecture</div>
        <div class="hero-title">Smart Teacher Assistant</div>
        <div class="hero-subtitle">
            Unified academic workspace for student analytics, lecture retrieval, and automated assessments &mdash; 
            <b>{date.today().strftime('%A, %B %d, %Y')}</b>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Data Fetching & Normalization -----------------------------------
students_raw = get_all_students()
students_df = pd.DataFrame(students_raw) if not isinstance(students_raw, pd.DataFrame) else students_raw

today_df = get_attendance_by_date(date.today().isoformat())
note_files = list_note_files()

total_students = len(students_df)
present_count = int((today_df["status"] == "Present").sum()) if (not today_df.empty and "status" in today_df.columns) else 0
absent_count = int((today_df["status"] == "Absent").sum()) if (not today_df.empty and "status" in today_df.columns) else 0
unmarked_count = max(0, total_students - (present_count + absent_count))
notes_count = len(note_files)

attendance_rate = round((present_count / total_students) * 100, 1) if total_students > 0 else 0.0

# Detect numeric marks/score column dynamically for performance metrics
score_col = None
if not students_df.empty:
    for candidate in ["marks", "score", "average", "grade", "percentage", "total_marks"]:
        if candidate in students_df.columns:
            score_col = candidate
            break
    if score_col is None:
        numeric_cols = [c for c in students_df.select_dtypes(include="number").columns if "id" not in c.lower()]
        if numeric_cols:
            score_col = numeric_cols[0]

avg_score_display = f"{students_df[score_col].mean():.1f}" if score_col else "N/A"

# ---------- Top KPI Strip ---------------------------------------------------
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Students", total_students)
col2.metric("Present Today", present_count, delta=f"{attendance_rate}% attendance" if total_students else None)
col3.metric("Absent Today", absent_count, delta_color="inverse")
col4.metric("Class Average", avg_score_display)
col5.metric("Indexed Notes", notes_count)

st.divider()

# ---------- Analytics Section: Pie Graph & Class Performance ----------------
st.subheader("Class Analytics & Performance Overview")

chart_col1, chart_col2 = st.columns([1, 1.4], gap="large")

with chart_col1:
    with st.container(border=True):
        st.markdown("**Today's Attendance Distribution**")
        if total_students == 0:
            st.info("No student records found. Load sample data below to view attendance breakdown.")
        else:
            att_data = pd.DataFrame({
                "Status": ["Present", "Absent", "Unmarked"],
                "Count": [present_count, absent_count, unmarked_count],
            })
            att_data = att_data[att_data["Count"] > 0]

            if PLOTLY_AVAILABLE:
                fig_pie = px.pie(
                    att_data,
                    names="Status",
                    values="Count",
                    hole=0.52,
                    color="Status",
                    color_discrete_map={
                        "Present": "#10B981",
                        "Absent": "#EF4444",
                        "Unmarked": "#94A3B8",
                    },
                )
                fig_pie.update_traces(textposition="inside", textinfo="percent+label")
                fig_pie.update_layout(
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=270,
                    showlegend=True,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.bar_chart(att_data.set_index("Status"), height=250)

with chart_col2:
    with st.container(border=True):
        st.markdown("**Student Academic Performance**")
        if students_df.empty or score_col is None:
            st.info("No student marks available yet. Add student scores or load sample data to inspect performance.")
        else:
            name_col = next((c for c in ["name", "student_name", "full_name"] if c in students_df.columns), students_df.columns[0])
            perf_df = students_df[[name_col, score_col]].dropna().sort_values(by=score_col, ascending=False)

            if PLOTLY_AVAILABLE:
                fig_bar = px.bar(
                    perf_df,
                    x=name_col,
                    y=score_col,
                    color=score_col,
                    color_continuous_scale="Blues",
                    labels={name_col: "Student", score_col: score_col.replace("_", " ").title()},
                )
                fig_bar.update_layout(
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=270,
                    coloraxis_showscale=False,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.bar_chart(perf_df.set_index(name_col)[score_col], height=250)

st.divider()

# ---------- Workspace Modules & System Controls -----------------------------
left_col, right_col = st.columns([2.1, 1], gap="large")

with left_col:
    st.subheader("Workspace Modules")
    st.caption("Navigate using the sidebar or launch any tool directly below.")

    modules = [
        {
            "title": "AI Assistant",
            "badge": "AGENT",
            "badge_class": "badge-agent",
            "desc": "Query live student records, attendance logs, and class performance using natural language tool calling.",
            "page": "pages/6_AI_Assistant.py",
        },
        {
            "title": "Class Notes",
            "badge": "RAG",
            "badge_class": "badge-rag",
            "desc": "Upload lecture documents and ask grounded questions directly answered from your indexed course material.",
            "page": "pages/5_Class_Notes.py",
        },
        {
            "title": "Quiz Generator",
            "badge": "AI TOOL",
            "badge_class": "badge-core",
            "desc": "Generate structured multiple-choice assessments with answer keys from topics or uploaded class notes.",
"page": "pages/3_Quiz_Generator.py",
},
{
    "title": "Assignment Generator",
    "badge": "AI TOOL",
    "badge_class": "badge-core",
    "desc": "Build custom homework sheets, analytical prompts, and grading rubrics aligned with your syllabus.",
    "page": "pages/4_Assignment_Generator.py",
},
{
    "title": "Students & Marks",
    "badge": "CORE",
    "badge_class": "badge-core",
    "desc": "Manage student rosters, import records via CSV, and update examination or coursework scores.",
    "page": "pages/1_Students.py",
},
{
    "title": "Attendance Tracker",
    "badge": "CORE",
    "badge_class": "badge-core",
    "desc": "Record daily classroom attendance and review historical participation summaries by date or student.",
    "page": "pages/2_Attendance.py",
},
]

for i in range(0, len(modules), 2):
    row_cols = st.columns(2, gap="medium")

    for idx, mod in enumerate(modules[i:i + 2]):
        with row_cols[idx]:
            st.markdown(
                f"""
                <div class="module-card">
                    <div class="module-header">
                        <h3>{mod['title']}</h3>
                        <span class="{mod['badge_class']}">{mod['badge']}</span>
                    </div>
                    <p>{mod['desc']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                f"Open {mod['title']}",
                key=f"btn_{mod['title']}",
                use_container_width=True,
            ):
                try:
                    st.switch_page(mod["page"])
                except Exception:
                    st.info(
                        f"Select '{mod['title']}' from the left sidebar."
                    )


with right_col:

    # System Diagnostics
    st.subheader("System Diagnostics")

    with st.container(border=True):
        if is_api_key_set():
            st.success("AI Engine Connected")
            st.markdown(
                f"Provider: Groq Cloud\n\nActive Model: {config.CHAT_MODEL}"
            )
        else:
            st.error("API Key Missing")
            st.markdown(
                "Add GROQ_API_KEY=gsk_... to your .env file "
                "and restart the server."
            )

    # Daily Action Alerts
    st.subheader("Today's Summary")

    with st.container(border=True):
        if not today_df.empty and "status" in today_df.columns:
            absent_rows = today_df[today_df["status"] == "Absent"]

            if not absent_rows.empty:
                name_col = next(
                    (
                        c for c in ["name", "student_name"]
                        if c in absent_rows.columns
                    ),
                    None,
                )

                if name_col:
                    absent_names = ", ".join(
                        absent_rows[name_col].astype(str).tolist()
                    )
                    st.warning(
                        f"Absent Today ({len(absent_rows)}): {absent_names}"
                    )
                else:
                    st.warning(
                        f"{len(absent_rows)} student(s) marked absent today."
                    )
            else:
                st.success("Full attendance recorded for today.")
        else:
            st.info("Attendance has not been recorded for today yet.")

    # Quick Setup
    st.subheader("Quick Setup")

    with st.container(border=True):
        st.markdown(
            "Populate the workspace with 8 sample students, "
            "marks, and 5 days of attendance:"
        )

        if st.button(
            "Load Sample Class Data",
            use_container_width=True,
            type="primary",
        ):
            added = load_sample_data()

            if added:
                st.success(
                    f"Added {added} students with marks and "
                    "5 days of attendance."
                )
                st.rerun()
            else:
                st.info("Sample data is already loaded.")

    st.caption(
        "Tip: After loading sample data, open Class Notes and "
        "click 'Use sample notes' to test RAG."
    )