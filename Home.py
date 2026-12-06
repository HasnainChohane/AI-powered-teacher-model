
"""
Smart Teacher Assistant - Main Application

Run:
    streamlit run Home.py
"""

import os
from datetime import date

import pandas as pd
import streamlit as st

import config
import ui

from attendance_service import get_attendance_by_date
from database import create_tables
from llm import is_api_key_set
from notes_service import list_note_files
from sample_data import load_sample_data
from student_service import get_all_students


try:
    import plotly.express as px
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Smart Teacher Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# FLOATING AI ASSISTANT STYLING
# =========================================================


# =========================================================
# MODERN UI STYLING — LIGHT & DARK THEME SUPPORT
# =========================================================

st.markdown(
    """
    <style>

    /* ---------------- GLOBAL LAYOUT ---------------- */

    .stApp {
        background: var(--background-color);
    }

    [data-testid="stAppViewContainer"] {
        background: var(--background-color);
    }

    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    /* ---------------- SIDEBAR ---------------- */

    [data-testid="stSidebar"] {
        background: var(--secondary-background-color);
        border-right: 1px solid var(--border-color);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-weight: 500;
    }

    [data-testid="stSidebar"] .stRadio label {
        padding: 9px 12px;
        border-radius: 9px;
        transition: background 0.2s ease;
    }

    [data-testid="stSidebar"] .stRadio label:hover {
        background: var(--background-color);
    }

    /* ---------------- HEADINGS ---------------- */

    h1 {
        font-size: 2rem !important;
        font-weight: 750 !important;
        letter-spacing: -0.8px;
    }

    h2 {
        font-size: 1.55rem !important;
        font-weight: 700 !important;
    }

    h3 {
        font-size: 1.25rem !important;
        font-weight: 700 !important;
    }

    h4 {
        font-size: 1.05rem !important;
        font-weight: 650 !important;
    }

    /* ---------------- DASHBOARD HEADER ---------------- */

    .dashboard-header {
        background:
            linear-gradient(
                120deg,
                var(--secondary-background-color),
                var(--background-color)
            );
        border: 1px solid var(--border-color);
        border-radius: 20px;
        padding: 30px 32px;
        margin-bottom: 26px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 5px 20px rgba(0,0,0,0.04);
    }

    .dashboard-header::after {
        content: "";
        position: absolute;
        width: 180px;
        height: 180px;
        right: -55px;
        top: -75px;
        border-radius: 50%;
        background: var(--primary-color);
        opacity: 0.09;
        pointer-events: none;
    }

    .dashboard-header h1 {
        font-size: 30px !important;
        margin: 0 0 10px 0;
        font-weight: 800 !important;
    }

    .dashboard-header p {
        color: var(--text-color);
        opacity: 0.72;
        font-size: 14px;
        line-height: 1.7;
        margin-bottom: 0;
    }

    /* ---------------- SECTION SPACING ---------------- */

    [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 16px;
    }

    div[data-testid="stMetric"] {
        background: var(--secondary-background-color);
        border: 1px solid var(--border-color);
        border-radius: 15px;
        padding: 19px 20px;
        min-height: 112px;
        transition: all 0.2s ease;
    }

    div[data-testid="stMetric"]:hover {
        border-color: var(--primary-color);
        transform: translateY(-2px);
    }

    [data-testid="stMetricLabel"] {
        font-size: 13px;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        font-size: 27px;
        font-weight: 750;
    }

    [data-testid="stMetricDelta"] {
        font-size: 12px;
    }

    /* ---------------- QUICK ACCESS CARDS ---------------- */

    .module-card {
        min-height: 130px;
        padding: 20px;
        margin-bottom: 12px;
        background: var(--secondary-background-color);
        border: 1px solid var(--border-color);
        border-radius: 15px;
        transition: all 0.22s ease;
    }

    .module-card:hover {
        transform: translateY(-3px);
        border-color: var(--primary-color);
        box-shadow: 0 8px 24px rgba(0,0,0,0.07);
    }

    .module-card h4 {
        font-size: 16px;
        font-weight: 700;
        margin: 0 0 10px 0;
        color: var(--text-color);
    }

    .module-card p {
        font-size: 13px;
        line-height: 1.65;
        opacity: 0.72;
        margin: 0;
        color: var(--text-color);
    }

    /* ---------------- BUTTONS ---------------- */

    div[data-testid="stButton"] > button,
    div[data-testid="stPageLink"] a {
        border-radius: 10px !important;
        min-height: 43px;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }

    div[data-testid="stButton"] > button:hover,
    div[data-testid="stPageLink"] a:hover {
        border-color: var(--primary-color) !important;
        transform: translateY(-1px);
    }

    div[data-testid="stButton"] > button[kind="primary"] {
        background: var(--primary-color) !important;
        border: 1px solid var(--primary-color) !important;
        color: white !important;
    }

    div[data-testid="stButton"] > button[kind="primary"] * {
        color: white !important;
        fill: white !important;
    }

    /* ---------------- INPUT FIELDS ---------------- */

    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input,
    .stDateInput input {
        border-radius: 9px !important;
        background: var(--secondary-background-color) !important;
        color: var(--text-color) !important;
        border-color: var(--border-color) !important;
    }

    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {
        opacity: 0.65 !important;
    }

    [data-baseweb="select"] {
        border-radius: 9px !important;
    }

    /* ---------------- DATA TABLES ---------------- */

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border-color);
        border-radius: 12px;
        overflow: hidden;
    }

    /* ---------------- CHART CONTAINERS ---------------- */

    [data-testid="stPlotlyChart"] {
        border-radius: 12px;
        overflow: hidden;
    }

    /* ---------------- EXPANDERS ---------------- */

    [data-testid="stExpander"] {
        border: 1px solid var(--border-color);
        border-radius: 12px;
        overflow: hidden;
    }

    /* ---------------- DIVIDERS ---------------- */

    hr {
        border-color: var(--border-color) !important;
        opacity: 0.65;
    }

    /* ---------------- ALERTS ---------------- */

    [data-testid="stAlert"] {
        border-radius: 11px;
    }

    /* ---------------- FLOATING AI BUTTON ---------------- */

    .st-key-floating_ai_button {
        position: fixed !important;
        right: 25px !important;
        bottom: 25px !important;
        width: auto !important;
        z-index: 999999 !important;
    }

    .st-key-floating_ai_button button {
        min-height: 52px !important;
        padding: 0 22px !important;
        border-radius: 30px !important;
        box-shadow: 0 5px 22px rgba(0,0,0,0.22) !important;
    }

    /* ---------------- FLOATING AI WINDOW ---------------- */

    .st-key-floating_ai_popup {
        position: fixed !important;
        right: 25px !important;
        bottom: 90px !important;
        width: min(420px, calc(100vw - 32px)) !important;
        max-height: calc(100vh - 120px) !important;
        overflow-y: auto !important;
        z-index: 999998 !important;
        background: var(--secondary-background-color) !important;
        border: 1px solid var(--border-color);
        border-radius: 17px !important;
        padding: 17px !important;
        box-shadow: 0 12px 40px rgba(0,0,0,0.25) !important;
    }

    .st-key-floating_ai_popup [data-testid="stChatMessage"] {
        border-radius: 12px;
    }

    .st-key-floating_ai_popup input {
        border-radius: 9px !important;
    }

    /* ---------------- FLOATING AI OVERLAY ---------------- */

    .st-key-floating_ai_overlay {
        position: fixed !important;
        inset: 0 !important;
        background: rgba(0,0,0,0.30) !important;
        z-index: 999997 !important;
        pointer-events: none !important;
    }

    /* ---------------- RESPONSIVE ---------------- */

    @media (max-width: 768px) {

        .block-container {
            padding: 1rem 1rem 2rem 1rem;
        }

        .dashboard-header {
            padding: 22px;
        }

        .dashboard-header h1 {
            font-size: 24px !important;
        }

        .st-key-floating_ai_button {
            right: 15px !important;
            bottom: 15px !important;
        }

        .st-key-floating_ai_popup {
            right: 10px !important;
            bottom: 75px !important;
            width: calc(100vw - 20px) !important;
            max-height: calc(100vh - 95px) !important;
        }
    }
    
/* =====================================================
   QUICK ACCESS - PROFESSIONAL NEUTRAL STYLE
   ===================================================== */

div[data-testid="stPageLink"] {
    width: 100% !important;
    margin-top: 5px !important;
}

div[data-testid="stPageLink"] a {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 100% !important;
    min-height: 44px !important;

    background: var(--secondary-background-color) !important;
    color: var(--text-color) !important;

    border: 1px solid var(--border-color) !important;
    border-radius: 9px !important;

    font-size: 14px !important;
    font-weight: 600 !important;
    text-decoration: none !important;
}

div[data-testid="stPageLink"] a *,
div[data-testid="stPageLink"] a p,
div[data-testid="stPageLink"] a span {
    color: var(--text-color) !important;
    fill: var(--text-color) !important;
}

div[data-testid="stPageLink"] a:hover {
    border-color: #8B5CF6 !important;
    background: var(--secondary-background-color) !important;
}

/* Quick Access cards */

.module-card {
    background: var(--secondary-background-color) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 14px !important;
}

.module-card h4 {
    color: var(--text-color) !important;
}

.module-card p {
    color: var(--text-color) !important;
    opacity: 0.75 !important;
}


    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

create_tables()


# =========================================================
# SESSION STATE
# =========================================================

if "dashboard_theme" not in st.session_state:
    st.session_state.dashboard_theme = "Light"

if "floating_ai_open" not in st.session_state:
    st.session_state.floating_ai_open = False

if "floating_ai_messages" not in st.session_state:
    st.session_state.floating_ai_messages = []


# =========================================================
# API KEY
# =========================================================

def get_groq_api_key():

    api_key = os.getenv("GROQ_API_KEY")

    if api_key:
        return api_key

    try:

        api_key = st.secrets.get("GROQ_API_KEY")

        if api_key:
            return api_key

    except Exception:
        pass

    return getattr(config, "GROQ_API_KEY", None)


# =========================================================
# FLOATING AI ASSISTANT
# =========================================================

FLOATING_AI_SYSTEM_PROMPT = """
You are the Smart Teacher Assistant.

You help users with:
- Student management
- Attendance management
- Student marks and academic performance
- Teaching and learning
- Quiz and assignment generation
- Class notes and educational materials
- Programming and educational technology
- Academic management systems

Do not invent student records, marks, attendance, or database information.

If a user asks for information requiring direct database access,
explain that they should open the Full AI Assistant.

Keep answers professional, clear, and concise.
"""


def generate_floating_ai_response(messages):

    from groq import Groq

    api_key = get_groq_api_key()

    if not api_key:
        raise ValueError("GROQ_API_KEY is not configured.")

    client = Groq(api_key=api_key)

    conversation = [
        {
            "role": "system",
            "content": FLOATING_AI_SYSTEM_PROMPT,
        }
    ]

    conversation.extend(messages[-10:])

    response = client.chat.completions.create(
        model=config.CHAT_MODEL,
        messages=conversation,
        temperature=0.3,
    )

    return (
        response.choices[0].message.content
        or "I could not generate a response."
    )


def render_floating_ai_assistant():

    if st.session_state.floating_ai_open:

        with st.container(key="floating_ai_overlay"):
            st.write("")

        with st.container(key="floating_ai_popup"):

            header_col, close_col = st.columns(
                [5, 1],
                vertical_alignment="center",
            )

            with header_col:

                st.markdown("### AI Assistant")
                st.caption("Smart Teacher Assistant")

            with close_col:

                if st.button(
                    "×",
                    key="floating_ai_close",
                ):

                    st.session_state.floating_ai_open = False
                    st.rerun()

            st.divider()

            if not st.session_state.floating_ai_messages:

                st.markdown(
                    "Welcome! How can I help you?"
                )

                st.caption(
                    "Ask about academics, teaching, programming, "
                    "or student management."
                )

            for message in st.session_state.floating_ai_messages:

                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

            with st.form(
                "floating_ai_form",
                clear_on_submit=True,
            ):

                user_message = st.text_input(
                    "Your message",
                    placeholder="Ask an academic question...",
                    label_visibility="collapsed",
                )

                send_col, clear_col = st.columns([3, 1])

                with send_col:

                    send_button = st.form_submit_button(
                        "Send",
                        type="primary",
                        use_container_width=True,
                    )

                with clear_col:

                    clear_button = st.form_submit_button(
                        "Clear",
                        use_container_width=True,
                    )

            if clear_button:

                st.session_state.floating_ai_messages = []
                st.rerun()

            if send_button:

                if not user_message.strip():

                    st.warning("Please enter a message.")

                elif not get_groq_api_key():

                    st.error(
                        "Groq API key is not configured."
                    )

                else:

                    st.session_state.floating_ai_messages.append(
                        {
                            "role": "user",
                            "content": user_message.strip(),
                        }
                    )

                    try:

                        with st.spinner("Thinking..."):

                            answer = generate_floating_ai_response(
                                st.session_state.floating_ai_messages
                            )

                        st.session_state.floating_ai_messages.append(
                            {
                                "role": "assistant",
                                "content": answer,
                            }
                        )

                    except Exception as error:

                        st.session_state.floating_ai_messages.append(
                            {
                                "role": "assistant",
                                "content": (
                                    "Unable to generate a response.\n\n"
                                    f"{error}"
                                ),
                            }
                        )

                    st.rerun()

            st.divider()

            st.page_link(
                "pages/6_AI_Assistant.py",
                label="Open Full AI Assistant",
                icon=":material/open_in_new:",
                use_container_width=True,
            )

    # -----------------------------------------------------
    # FLOATING ASSISTANT BUTTON
    # -----------------------------------------------------

    with st.container(key="floating_ai_button"):

        button_label = (
            "Close Assistant"
            if st.session_state.floating_ai_open
            else "AI Assistant"
        )

        if st.button(
            button_label,
            key="floating_ai_toggle",
            type="primary",
            icon=":material/chat:",
        ):

            st.session_state.floating_ai_open = (
                not st.session_state.floating_ai_open
            )

            st.rerun()


# =========================================================
# HOME DASHBOARD
# =========================================================
# =========================================================
# HOME DASHBOARD
# =========================================================

def render_chart_placeholder(message: str, colors: dict):
    st.markdown(
        f"""<div style="box-sizing: border-box; width: 100%; min-height: 240px; display: flex; align-items: center; justify-content: center; text-align: center; padding: 20px; color: {colors['muted']}; font-size: 14px;">
{message}
</div>""",
        unsafe_allow_html=True,
    )



def render_home():

    colors = ui.get_theme_colors()

    # -----------------------------------------------------
    # FETCH DATA
    # -----------------------------------------------------

    students_raw = get_all_students()

    students_df = (
        students_raw.copy()
        if isinstance(students_raw, pd.DataFrame)
        else pd.DataFrame(students_raw or [])
    )

    attendance_raw = get_attendance_by_date(
        date.today().isoformat()
    )

    attendance_df = (
        attendance_raw.copy()
        if isinstance(attendance_raw, pd.DataFrame)
        else pd.DataFrame(attendance_raw or [])
    )

    note_files = list_note_files() or []

    total_students = len(students_df)
    total_notes = len(note_files)

    present_count = 0
    absent_count = 0

    if (
        not attendance_df.empty
        and "status" in attendance_df.columns
    ):

        statuses = (
            attendance_df["status"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        present_count = int(
            (statuses == "present").sum()
        )

        absent_count = int(
            (statuses == "absent").sum()
        )

    unmarked_count = max(
        0,
        total_students - present_count - absent_count,
    )

    # -----------------------------------------------------
    # FIND SCORE COLUMN
    # -----------------------------------------------------

    score_col = None

    for column in [
        "marks",
        "score",
        "average",
        "grade",
        "percentage",
        "total_marks",
    ]:

        if column in students_df.columns:
            score_col = column
            break

    if score_col is None and not students_df.empty:

        numeric_columns = [
            column
            for column in students_df.select_dtypes(
                include="number"
            ).columns
            if "id" not in column.lower()
        ]

        if numeric_columns:
            score_col = numeric_columns[0]

    # =====================================================
    # HEADER
    # =====================================================

        st.markdown(
        f"""<div class="dashboard-header">
<h1>Smart Teacher Assistant</h1>
<p>Manage students, attendance, assessments, and learning materials.</p>
<p style="margin-top:8px; font-size:12px;">{date.today().strftime("%A, %d %B %Y")}</p>
</div>""",
        unsafe_allow_html=True,
    )

    # =====================================================
    # OVERVIEW
    # =====================================================

    st.subheader("Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", total_students)
    col2.metric("Present Today", present_count)
    col3.metric("Absent Today", absent_count)
    col4.metric("Indexed Notes", total_notes)

    # =====================================================
    # CLASS ANALYTICS
    # =====================================================

    st.divider()
    st.subheader("Class Analytics")

    chart_col1, chart_col2 = st.columns(
        [1, 1.5],
        gap="large",
    )

    plot_template = (
        "plotly_dark"
        if st.session_state.dashboard_theme == "Dark"
        else "plotly_white"
    )

    # -----------------------------------------------------
    # ATTENDANCE DISTRIBUTION
    # -----------------------------------------------------

    with chart_col1:

        with st.container(border=True):

            st.markdown("**Attendance Distribution**")

            if total_students == 0:

                ui.render_empty_state(
                    "Add students to view attendance analytics."
                )

            elif PLOTLY_AVAILABLE:

                attendance_data = pd.DataFrame(
                    {
                        "Status": [
                            "Present",
                            "Absent",
                            "Unmarked",
                        ],
                        "Count": [
                            present_count,
                            absent_count,
                            unmarked_count,
                        ],
                    }
                )

                attendance_data = attendance_data[
                    attendance_data["Count"] > 0
                ]

                if not attendance_data.empty:

                    fig = px.pie(
                        attendance_data,
                        names="Status",
                        values="Count",
                        hole=0.55,
                        color="Status",
                        color_discrete_map={
                            "Present": "#10B981",
                            "Absent": "#EF4444",
                            "Unmarked": "#94A3B8",
                        },
                    )

                    fig.update_traces(
                        textposition="inside",
                        textinfo="percent+label",
                    )

                    fig.update_layout(
                        template=plot_template,
                        height=280,
                        margin=dict(
                            t=10,
                            b=10,
                            l=10,
                            r=10,
                        ),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font=dict(color=colors["text"]),
                        legend=dict(
                            font=dict(color=colors["text"])
                        ),
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                        config={"displayModeBar": False},
                    )

                else:

                    ui.render_empty_state(
                        "No attendance records are available."
                    )

            else:

                ui.render_empty_state(
                    "Install Plotly to display attendance charts."
                )

    # -----------------------------------------------------
    # STUDENT PERFORMANCE
    # -----------------------------------------------------

    with chart_col2:

        with st.container(border=True):

            st.markdown("**Student Performance**")

            if students_df.empty or score_col is None:

                ui.render_empty_state(
                    "Student marks will appear here when available."
                )

            else:

                name_col = next(
                    (
                        column
                        for column in [
                            "name",
                            "student_name",
                            "full_name",
                        ]
                        if column in students_df.columns
                    ),
                    None,
                )

                if name_col is None:

                    ui.render_empty_state(
                        "A student name column is required for this chart."
                    )

                else:

                    performance_df = students_df[
                        [name_col, score_col]
                    ].copy()

                    performance_df[score_col] = pd.to_numeric(
                        performance_df[score_col],
                        errors="coerce",
                    )

                    performance_df = (
                        performance_df
                        .dropna()
                        .sort_values(
                            score_col,
                            ascending=False,
                        )
                    )

                    if performance_df.empty:

                        ui.render_empty_state(
                            "No numeric student marks are available."
                        )

                    elif PLOTLY_AVAILABLE:

                        fig = px.bar(
                            performance_df,
                            x=name_col,
                            y=score_col,
                            color=score_col,
                            color_continuous_scale="Blues",
                            labels={
                                name_col: "Student",
                                score_col: score_col.replace(
                                    "_", " "
                                ).title(),
                            },
                        )

                        fig.update_layout(
                            template=plot_template,
                            height=280,
                            margin=dict(
                                t=10,
                                b=20,
                                l=10,
                                r=10,
                            ),
                            coloraxis_showscale=False,
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color=colors["text"]),
                            xaxis=dict(
                                title="Student",
                                showgrid=False,
                                color=colors["muted"],
                                tickangle=-25,
                            ),
                            yaxis=dict(
                                title=score_col.replace(
                                    "_", " "
                                ).title(),
                                showgrid=True,
                                gridcolor=colors["border"],
                                color=colors["muted"],
                                zerolinecolor=colors["border"],
                            ),
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True,
                            config={"displayModeBar": False},
                        )

                    else:

                        ui.render_empty_state(
                            "Install Plotly to display student performance."
                        )

    # =====================================================
    # QUICK ACCESS
    # =====================================================

    st.divider()
    st.subheader("Quick Access")

    st.caption(
        "Open a module to manage your academic workspace."
    )

    modules = [
        (
            "Students & Marks",
            "Manage student records, examination marks, and results.",
            "pages/1_Students.py",
        ),
        (
            "Attendance",
            "Record and review daily classroom attendance.",
            "pages/2_Attendance.py",
        ),
        (
            "Quiz Generator",
            "Create quizzes and multiple-choice assessments.",
            "pages/3_Quiz_Generator.py",
        ),
        (
            "Assignment Generator",
            "Generate assignments and grading rubrics.",
            "pages/4_Assignment_Generator.py",
        ),
        (
            "Class Notes",
            "Upload lecture notes and search course materials.",
            "pages/5_Class_Notes.py",
        ),
        (
            "AI Assistant",
            "Ask academic questions and explore AI assistance.",
            "pages/6_AI_Assistant.py",
        ),
    ]

    for start in range(0, len(modules), 3):

        columns = st.columns(3, gap="medium")

        for column, module in zip(
            columns,
            modules[start:start + 3],
        ):

            title, description, page_path = module

            with column:

                st.markdown(
                    f"""
                    <div class="module-card">
                        <h4>{title}</h4>
                        <p>{description}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.page_link(
                    page_path,
                    label=f"Open {title}",
                    use_container_width=True,
                )

    # =====================================================
    # SYSTEM STATUS AND QUICK SETUP
    # =====================================================

    st.divider()

    left_col, right_col = st.columns(2, gap="large")

    # -----------------------------------------------------
    # AI ENGINE STATUS
    # -----------------------------------------------------

    with left_col:

        st.subheader("System Status")

        api_connected = is_api_key_set()

        status_color = (
            colors["success"]
            if api_connected
            else colors["warning"]
        )

        status_text = (
            "Connected"
            if api_connected
            else "Not Connected"
        )

        status_description = (
            f"Provider: Groq Cloud | Model: {config.CHAT_MODEL}"
            if api_connected
            else "Configure GROQ_API_KEY in your .env file."
        )

        with st.container(border=True):
            st.markdown(
                f"""<div style="background:{colors['card']}; border:1px solid {colors['border']}; border-radius:12px; padding:18px; color:{colors['text']};">
<div style="display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom:10px;">
<span style="color:{colors['text']}; font-size:15px; font-weight:650;">AI Engine</span>
<span style="background:{status_color}20; color:{status_color}; border:1px solid {status_color}50; padding:5px 11px; border-radius:20px; font-size:12px; font-weight:650;">● {status_text}</span>
</div>
<p style="color:{colors['muted']}; font-size:13px; margin:0; line-height:1.6;">{status_description}</p>
</div>""",
                unsafe_allow_html=True,
            )


    # -----------------------------------------------------
    # QUICK SETUP
    # -----------------------------------------------------

    with right_col:

        st.subheader("Quick Setup")

        with st.container(border=True):

            st.markdown(
                f"""
                <p style="
                    color:{colors['text']};
                    font-size:14px;
                    margin:0 0 12px 0;
                ">
                    Load sample students, marks, and attendance
                    to explore the dashboard.
                </p>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                "Load Sample Class Data",
                type="primary",
                use_container_width=True,
            ):

                try:

                    result = load_sample_data()

                    if result:

                        st.success(
                            f"Successfully loaded sample data: {result}"
                        )

                    else:

                        st.info(
                            "Sample data is already loaded or no new "
                            "records were added."
                        )

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to load sample data: {error}"
                    )

    # =====================================================
    # FLOATING AI ASSISTANT
    # =====================================================

    render_floating_ai_assistant()


# =========================================================
# NAVIGATION
# =========================================================

pages = [
    st.Page(
        render_home,
        title="Home",
        icon=":material/home:",
        default=True,
        url_path="home",
    ),

    st.Page(
        "pages/1_Students.py",
        title="Students & Marks",
        icon=":material/groups:",
        url_path="students",
    ),

    st.Page(
        "pages/2_Attendance.py",
        title="Attendance",
        icon=":material/event_available:",
        url_path="attendance",
    ),

    st.Page(
        "pages/3_Quiz_Generator.py",
        title="Quiz Generator",
        icon=":material/quiz:",
        url_path="quiz-generator",
    ),

    st.Page(
        "pages/4_Assignment_Generator.py",
        title="Assignment Generator",
        icon=":material/assignment:",
        url_path="assignment-generator",
    ),

    st.Page(
        "pages/5_Class_Notes.py",
        title="Class Notes",
        icon=":material/menu_book:",
        url_path="class-notes",
    ),

    st.Page(
        "pages/6_AI_Assistant.py",
        title="AI Assistant",
        icon=":material/smart_toy:",
        url_path="ai-assistant",
    ),

    st.Page(
        "pages/7_AI_Teacher.py",
        title="AI Teacher",
        icon=":material/school:",
    ),
]


# =========================================================
# START APPLICATION — EXECUTE ONLY ONCE
# =========================================================

current_page = st.navigation(
    pages,
    position="hidden",
)

ui.apply_theme()

ui.render_sidebar(
    pages,
    current_page,
)

current_page.run()
