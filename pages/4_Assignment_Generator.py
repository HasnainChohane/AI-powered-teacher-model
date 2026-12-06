
import re
import html
import uuid
from io import BytesIO
from datetime import datetime

import streamlit as st
import ui

from assignment_service import ASSIGNMENT_TYPES, generate_assignment
from llm import is_api_key_set
from notes_service import notes_ready

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    Table,
    TableStyle,
)


# =========================================================
# THEME
# =========================================================

ui.apply_theme()
theme = ui.get_theme_colors()

BG = theme.get("background", theme.get("page", "#0E1117"))
CARD_BG = theme.get("card", "#171E2B")
TEXT = theme.get("text", "#F1F5F9")
MUTED = theme.get("muted", "#A0AEC0")
BORDER = theme.get("border", "#303B4D")
PRIMARY = theme.get("primary", "#60A5FA")


st.markdown(
    f"""
    <style>

    /* =====================================================
       HEADER
    ===================================================== */

    .assignment-header {{
        font-size: 2rem;
        font-weight: 750;
        color: {TEXT} !important;
        margin-bottom: 5px;
    }}

    .assignment-subtitle {{
        color: {MUTED} !important;
        font-size: 0.98rem;
        margin-bottom: 25px;
    }}

    .assignment-section {{
        font-size: 1.15rem;
        font-weight: 700;
        color: {TEXT} !important;
        margin-bottom: 12px;
    }}

    /* =====================================================
       INFORMATION CARDS
    ===================================================== */

    .assignment-info-card {{
        background: {CARD} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }}

    .assignment-info-label {{
        color: {MUTED} !important;
        font-size: 0.82rem;
        margin-bottom: 5px;
    }}

    .assignment-info-value {{
        color: {TEXT} !important;
        font-size: 1.05rem;
        font-weight: 700;
        overflow-wrap: anywhere;
    }}

    /* =====================================================
       EMPTY STATE
    ===================================================== */

    .assignment-empty-state {{
        background: {CARD} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 12px;
        padding: 24px;
        margin-top: 12px;
        color: {TEXT} !important;
    }}

    .assignment-empty-state h3 {{
        color: {TEXT} !important;
        font-size: 17px;
        margin-bottom: 8px;
    }}

    .assignment-empty-state p {{
        color: {MUTED} !important;
        font-size: 14px;
        margin-bottom: 0;
    }}

    /* =====================================================
       BUTTONS
    ===================================================== */

    div.stButton > button,
    div.stDownloadButton > button {{
        border-radius: 8px;
        font-weight: 600;
    }}

    /* =====================================================
       FORM
    ===================================================== */

    div[data-testid="stForm"] {{
        background: {CARD} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 12px;
        padding: 20px;
    }}

    /* =====================================================
       INPUTS
    ===================================================== */

    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stNumberInput"] input {{
        background: {theme["input"]} !important;
        color: {TEXT} !important;
        border-color: {BORDER} !important;
    }}

    [data-testid="stSelectbox"] div[data-baseweb="select"] {{
        background: {theme["input"]} !important;
        color: {TEXT} !important;
    }}

    /* =====================================================
       TABS
    ===================================================== */

    [data-testid="stTabs"] button {{
        color: {TEXT} !important;
    }}

    /* =====================================================
       FIXED BOTTOM AREA
    ===================================================== */

    [data-testid="stBottom"],
    [data-testid="stBottom"] > div {{
        background: {BG} !important;
        border-color: {BORDER} !important;
    }}

    [data-testid="stBottom"] textarea {{
        background: {theme["input"]} !important;
        color: {TEXT} !important;
        border-color: {BORDER} !important;
    }}

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "assignment": None,
    "assignment_details": None,
    "assignment_id": None,
    "assignment_created_at": None,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# PDF GENERATION
# =========================================================

def create_assignment_pdf(assignment, details, assignment_id, created_at):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=22 * mm,
        bottomMargin=20 * mm,
        title=f"Assignment - {details['topic']}",
        author="Smart Teacher",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "AssignmentTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=25,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=8,
    )

    subtitle_style = ParagraphStyle(
        "AssignmentSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=16,
    )

    heading_style = ParagraphStyle(
        "AssignmentHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#1D4ED8"),
        spaceBefore=12,
        spaceAfter=7,
    )

    body_style = ParagraphStyle(
        "AssignmentBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=15,
        textColor=colors.HexColor("#273449"),
        spaceAfter=7,
    )

    bullet_style = ParagraphStyle(
        "AssignmentBullet",
        parent=body_style,
        leftIndent=14,
        firstLineIndent=-9,
        spaceAfter=5,
    )

    metadata_style = ParagraphStyle(
        "AssignmentMetadata",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#334155"),
    )

    story = []

    story.append(
        Paragraph("ASSIGNMENT", title_style)
    )

    story.append(
        Paragraph(
            "Smart Teacher | Academic Management System",
            subtitle_style,
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#CBD5E1"),
            spaceAfter=14,
        )
    )

    metadata = [
        [
            Paragraph("<b>Assignment ID:</b>", metadata_style),
            Paragraph(html.escape(str(assignment_id)), metadata_style),
        ],
        [
            Paragraph("<b>Topic:</b>", metadata_style),
            Paragraph(html.escape(str(details["topic"])), metadata_style),
        ],
        [
            Paragraph("<b>Assignment Type:</b>", metadata_style),
            Paragraph(html.escape(str(details["type"])), metadata_style),
        ],
        [
            Paragraph("<b>Class / Grade:</b>", metadata_style),
            Paragraph(html.escape(str(details["grade"])), metadata_style),
        ],
        [
            Paragraph("<b>Total Tasks:</b>", metadata_style),
            Paragraph(str(details["tasks"]), metadata_style),
        ],
        [
            Paragraph("<b>Created:</b>", metadata_style),
            Paragraph(html.escape(str(created_at)), metadata_style),
        ],
    ]

    metadata_table = Table(
        metadata,
        colWidths=[42 * mm, 115 * mm],
        hAlign="LEFT",
    )

    metadata_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.HexColor("#F1F5F9"),
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#CBD5E1"),
                ),
                (
                    "INNERGRID",
                    (0, 0),
                    (-1, -1),
                    0.3,
                    colors.HexColor("#E2E8F0"),
                ),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )

    story.append(metadata_table)
    story.append(Spacer(1, 18))

    story.append(
        Paragraph("Assignment Content", heading_style)
    )

    # -----------------------------------------------------
    # MARKDOWN CONVERSION
    # -----------------------------------------------------

    def convert_inline_markdown(value):

        value = html.escape(value)

        value = re.sub(
            r"\*\*(.+?)\*\*",
            r"<b>\1</b>",
            value,
        )

        value = re.sub(
            r"\*(.+?)\*",
            r"<i>\1</i>",
            value,
        )

        value = re.sub(
            r"`(.+?)`",
            r"<font name='Courier'>\1</font>",
            value,
        )

        return value

    lines = str(assignment).splitlines()
    paragraph_lines = []

    def add_paragraph():

        if paragraph_lines:

            content = " ".join(paragraph_lines).strip()

            if content:

                story.append(
                    Paragraph(
                        convert_inline_markdown(content),
                        body_style,
                    )
                )

            paragraph_lines.clear()

    for line in lines:

        line = line.strip()

        if not line:

            add_paragraph()
            continue

        if line.startswith("### "):

            add_paragraph()

            story.append(
                Paragraph(
                    convert_inline_markdown(line[4:]),
                    heading_style,
                )
            )

        elif line.startswith("## "):

            add_paragraph()

            story.append(
                Paragraph(
                    convert_inline_markdown(line[3:]),
                    heading_style,
                )
            )

        elif line.startswith("# "):

            add_paragraph()

            story.append(
                Paragraph(
                    convert_inline_markdown(line[2:]),
                    heading_style,
                )
            )

        elif line.startswith(("- ", "* ")):

            add_paragraph()

            story.append(
                Paragraph(
                    "&#8226; " + convert_inline_markdown(line[2:]),
                    bullet_style,
                )
            )

        elif re.match(r"^\d+[\.\)]\s+", line):

            add_paragraph()

            number = line.split(maxsplit=1)[0]
            text = re.sub(r"^\d+[\.\)]\s+", "", line)

            story.append(
                Paragraph(
                    convert_inline_markdown(number)
                    + " "
                    + convert_inline_markdown(text),
                    bullet_style,
                )
            )

        else:

            paragraph_lines.append(line)

    add_paragraph()

    # -----------------------------------------------------
    # PAGE NUMBER
    # -----------------------------------------------------

    def add_page_number(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            20 * mm,
            11 * mm,
            f"Assignment ID: {assignment_id}",
        )

        canvas.drawRightString(
            A4[0] - 20 * mm,
            11 * mm,
            f"Page {doc.page}",
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    buffer.seek(0)

    return buffer.getvalue()


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def clear_assignment():

    st.session_state.assignment = None
    st.session_state.assignment_details = None
    st.session_state.assignment_id = None
    st.session_state.assignment_created_at = None


def safe_filename(value):

    value = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        str(value),
    )

    return value.strip("_") or "assignment"


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="assignment-header">Assignment Generator</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="assignment-subtitle">
        Create structured, topic-based assignments using AI and your class notes.
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# API CHECK
# =========================================================

if not is_api_key_set():

    st.error(
        "Groq API key not found. Add GROQ_API_KEY to your .env file "
        "and restart the application."
    )

    st.stop()


# =========================================================
# ASSIGNMENT FORM
# =========================================================

st.markdown("### Assignment Settings")

rag_available = notes_ready()

with st.container(border=True):

    topic = st.text_input(
        "Assignment Topic",
        placeholder="Example: Factors affecting photosynthesis",
        key="assignment_topic_input",
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        assignment_type = st.selectbox(
            "Assignment Type",
            ASSIGNMENT_TYPES,
            key="assignment_type_input",
        )

    with col2:

        grade = st.text_input(
            "Class / Grade",
            value="Grade 8",
            key="assignment_grade_input",
        )

    with col3:

        num_tasks = st.slider(
            "Number of Tasks",
            min_value=1,
            max_value=10,
            value=5,
            key="assignment_tasks_input",
        )

    instructions = st.text_area(
        "Additional Instructions",
        placeholder=(
            "Include real-life examples, short questions, "
            "and critical-thinking questions."
        ),
        height=100,
        key="assignment_instructions_input",
    )

    st.divider()

    use_notes = st.checkbox(
        "Use my class notes (RAG)",
        value=rag_available,
        disabled=not rag_available,
        help="Use uploaded class notes as additional context.",
        key="assignment_use_notes_input",
    )

    if rag_available:

        st.caption("Your class notes are available.")

    else:

        st.caption(
            "No class notes found. Add notes from the Class Notes page."
        )

    submitted = st.button(
        "Generate Assignment",
        type="primary",
        width="stretch",
        key="assignment_generate_button",
    )


# =========================================================
# GENERATE ASSIGNMENT
# =========================================================

if submitted:

    if not topic.strip():

        st.warning("Please enter an assignment topic.")

    elif not grade.strip():

        st.warning("Please enter a class or grade.")

    else:

        with st.spinner("Generating your assignment..."):

            try:

                result = generate_assignment(
                    topic.strip(),
                    assignment_type,
                    grade.strip(),
                    num_tasks,
                    instructions.strip(),
                    use_notes,
                )

                if not result or not str(result).strip():

                    st.error(
                        "The AI returned an empty assignment. Please try again."
                    )

                else:

                    st.session_state.assignment = str(result)

                    st.session_state.assignment_id = (
                        "ASN-" + uuid.uuid4().hex[:10].upper()
                    )

                    st.session_state.assignment_created_at = (
                        datetime.now().strftime("%d %b %Y, %I:%M %p")
                    )

                    st.session_state.assignment_details = {
                        "topic": topic.strip(),
                        "type": assignment_type,
                        "grade": grade.strip(),
                        "tasks": num_tasks,
                    }

                    st.success(
                        "Assignment generated successfully."
                    )

            except Exception as error:

                st.error(
                    "The AI could not generate the assignment."
                )

                st.exception(error)


# =========================================================
# ASSIGNMENT PREVIEW
# =========================================================

assignment = st.session_state.assignment
details = st.session_state.assignment_details
assignment_id = st.session_state.assignment_id
created_at = st.session_state.assignment_created_at


if assignment and details:

    st.divider()

    st.markdown("## Generated Assignment")

    # -----------------------------------------------------
    # ASSIGNMENT ID
    # -----------------------------------------------------

    st.markdown(
        f"""
        <div class="assignment-info-card">
            <div class="assignment-info-label">
                Assignment ID
            </div>

            <div class="assignment-info-value">
                {html.escape(str(assignment_id or ""))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------
    # METADATA
    # -----------------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Assignment Type",
            details["type"],
        )

    with col2:

        st.metric(
            "Class / Grade",
            details["grade"],
        )

    with col3:

        st.metric(
            "Total Tasks",
            details["tasks"],
        )

    st.caption(f"Topic: {details['topic']}")
    st.caption(f"Created: {created_at}")

    st.divider()

    # -----------------------------------------------------
    # PREVIEW TABS
    # -----------------------------------------------------

    tab_preview, tab_source = st.tabs(
        [
            "Assignment Preview",
            "Markdown Source",
        ]
    )

    with tab_preview:

        st.markdown("### Assignment Content")

        st.markdown(assignment)

    with tab_source:

        st.code(
            assignment,
            language="markdown",
        )

    # -----------------------------------------------------
    # DOWNLOADS
    # -----------------------------------------------------

    st.divider()

    st.markdown("### Download Assignment")

    pdf_data = create_assignment_pdf(
        assignment,
        details,
        assignment_id,
        created_at,
    )

    filename = safe_filename(details["topic"])

    col1, col2, col3 = st.columns(3)

    with col1:

        st.download_button(
            "Download PDF",
            data=pdf_data,
            file_name=f"{filename}_{assignment_id}.pdf",
            mime="application/pdf",
            type="primary",
            width="stretch",
        )

    with col2:

        st.download_button(
            "Download Markdown",
            data=assignment,
            file_name=f"{filename}_{assignment_id}.md",
            mime="text/markdown",
            width="stretch",
        )

    with col3:

        st.download_button(
            "Download Text",
            data=assignment,
            file_name=f"{filename}_{assignment_id}.txt",
            mime="text/plain",
            width="stretch",
        )

    st.divider()

    if st.button(
        "Clear Assignment",
        width="stretch",
        key="clear_generated_assignment",
    ):

        clear_assignment()

        st.rerun()


# =========================================================
# EMPTY STATE
# =========================================================

else:

    st.markdown(
        """
        <div class="assignment-empty-state">
            <h3>Your assignment will appear here</h3>
            <p>
                Enter a topic and configure the settings above
                to generate your first assignment.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# FLOATING AI ASSISTANT
# =========================================================

try:

    from floating_assistant import render_floating_ai_assistant

    render_floating_ai_assistant()

except ImportError:

    pass
