
import html
from io import BytesIO

import streamlit as st

from database import create_tables
from llm import is_api_key_set
from notes_service import notes_ready
from quiz_service import correct_option, generate_quiz

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    KeepTogether,
)

import ui


# =========================================================
# INITIALIZATION
# =========================================================

create_tables()

# Home.py controls the main page configuration.
# Do not call st.set_page_config again here.

ui.apply_theme()


# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "quiz": None,
    "quiz_answers": {},
    "quiz_submitted": False,
    "quiz_topic": "",
    "quiz_grade": "Grade 8",
    "quiz_difficulty": "medium",
    "quiz_role": "Student",
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# THEME
# =========================================================

dark_mode = (
    st.session_state.get("dashboard_theme", "Light") == "Dark"
)

if dark_mode:
    CARD = "#1B2230"
    TEXT = "#F1F5F9"
    MUTED = "#A0AEC0"
    BORDER = "#303B4D"
    PRIMARY = "#60A5FA"
    SUCCESS = "#34D399"
    BACKGROUND = "#161B26"
else:
    CARD = "#FFFFFF"
    TEXT = "#172033"
    MUTED = "#64748B"
    BORDER = "#E2E8F0"
    PRIMARY = "#2563EB"
    SUCCESS = "#059669"
    BACKGROUND = "#F8FAFC"


# =========================================================
# CSS
# =========================================================

st.markdown(
    f"""
    <style>
        .block-container {{
            max-width: 1450px;
            padding-top: 1.8rem;
            padding-bottom: 3rem;
        }}

        .page-title {{
            font-size: 31px;
            font-weight: 800;
            color: {TEXT};
            margin-bottom: 4px;
        }}

        .page-description {{
            font-size: 14px;
            color: {MUTED};
            margin-bottom: 25px;
        }}

        .section-title {{
            font-size: 20px;
            font-weight: 750;
            color: {TEXT};
            margin: 15px 0;
        }}

        .info-card {{
            padding: 18px;
            border-radius: 12px;
            border: 1px solid {BORDER};
            background: {CARD};
            min-height: 105px;
        }}

        .info-label {{
            font-size: 13px;
            color: {MUTED};
        }}

        .info-value {{
            font-size: 25px;
            font-weight: 750;
            color: {TEXT};
            margin-top: 8px;
        }}

        .question-card {{
            padding: 18px;
            border: 1px solid {BORDER};
            border-radius: 12px;
            background: {CARD};
            margin-bottom: 12px;
        }}

        .question-number {{
            font-size: 12px;
            font-weight: 700;
            color: {MUTED};
            margin-bottom: 8px;
        }}

        .question-text {{
            font-size: 17px;
            font-weight: 650;
            line-height: 1.5;
            color: {TEXT};
        }}

        .option-card {{
            padding: 11px 14px;
            margin: 7px 0;
            border: 1px solid {BORDER};
            border-radius: 8px;
            background: {CARD};
            color: {TEXT};
            font-size: 14px;
        }}

        .answer-card {{
            padding: 13px;
            margin: 10px 0 18px 0;
            border-left: 3px solid {SUCCESS};
            border-radius: 7px;
            background: {CARD};
            color: {TEXT};
        }}

        .answer-card p {{
            color: {MUTED};
            margin: 6px 0 0 0;
        }}

        .status-card {{
            padding: 22px;
            text-align: center;
            border: 1px solid {BORDER};
            border-radius: 12px;
            background: {CARD};
            color: {TEXT};
        }}

        div.stButton > button,
        div.stDownloadButton > button {{
            border-radius: 8px;
            font-weight: 600;
            min-height: 42px;
        }}

        div[data-testid="stRadio"] {{
            padding-top: 5px;
        }}

        div[data-testid="stMetric"] {{
            background: {CARD};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 14px;
        }}

        div[data-testid="stMetricLabel"],
        div[data-testid="stMetricValue"] {{
            color: {TEXT};
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def info_card(label, value):
    st.markdown(
        f"""
        <div class="info-card">
            <div class="info-label">{html.escape(str(label))}</div>
            <div class="info-value">{html.escape(str(value))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def reset_quiz():
    st.session_state.quiz = None
    st.session_state.quiz_answers = {}
    st.session_state.quiz_submitted = False
    st.session_state.quiz_topic = ""
    st.session_state.quiz_grade = "Grade 8"
    st.session_state.quiz_difficulty = "medium"


def get_score(quiz):
    score = 0

    for number, question in enumerate(quiz.questions, start=1):
        selected = st.session_state.quiz_answers.get(number)

        if selected == correct_option(question):
            score += 1

    return score


def safe_filename(value):
    filename = "".join(
        character if character.isalnum() or character in "-_"
        else "_"
        for character in str(value)
    ).strip("_")

    return filename or "quiz"


# =========================================================
# PDF GENERATOR
# =========================================================

def create_quiz_pdf(
    quiz,
    teacher_version=False,
    result_mode=False,
    answers=None,
):
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=str(quiz.title),
        author="Smart Teacher Assistant",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "QuizTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=24,
        textColor=colors.HexColor("#172033"),
        alignment=TA_CENTER,
        spaceAfter=8,
    )

    subtitle_style = ParagraphStyle(
        "QuizSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
        spaceAfter=18,
    )

    question_style = ParagraphStyle(
        "QuestionStyle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=16,
        textColor=colors.HexColor("#172033"),
        spaceAfter=8,
    )

    option_style = ParagraphStyle(
        "OptionStyle",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#334155"),
    )

    answer_style = ParagraphStyle(
        "AnswerStyle",
        parent=styles["Normal"],
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#047857"),
    )

    story = []

    story.append(
        Paragraph(
            html.escape(str(quiz.title)),
            title_style,
        )
    )

    if result_mode:
        subtitle = "STUDENT RESULT REPORT"
    elif teacher_version:
        subtitle = "TEACHER VERSION - ANSWERS INCLUDED"
    else:
        subtitle = "STUDENT VERSION - QUESTIONS ONLY"

    story.append(
        Paragraph(
            subtitle,
            subtitle_style,
        )
    )

    if result_mode:
        total = len(quiz.questions)
        score = sum(
            1
            for number, question in enumerate(
                quiz.questions,
                start=1,
            )
            if answers.get(number) == correct_option(question)
        )

        percentage = (score / total * 100) if total else 0

        story.append(
            Paragraph(
                f"<b>Score:</b> {score}/{total}"
                f"&nbsp;&nbsp;&nbsp;&nbsp;"
                f"<b>Percentage:</b> {percentage:.1f}%",
                option_style,
            )
        )

    else:
        story.append(
            Paragraph(
                "Name: ____________________________________"
                "&nbsp;&nbsp;&nbsp;&nbsp;"
                "Date: ____________________",
                option_style,
            )
        )

    story.append(Spacer(1, 8 * mm))

    for number, question in enumerate(quiz.questions, start=1):

        content = []

        content.append(
            Paragraph(
                f"Q{number}. {html.escape(str(question.question))}",
                question_style,
            )
        )

        for index, option in enumerate(question.options[:4]):
            letter = chr(65 + index)

            content.append(
                Paragraph(
                    f"{letter}) {html.escape(str(option))}",
                    option_style,
                )
            )

            content.append(Spacer(1, 2 * mm))

        if result_mode:
            selected = answers.get(number)
            right = correct_option(question)

            selected_text = (
                str(selected) if selected is not None
                else "Not answered"
            )

            result_text = (
                "Correct"
                if selected == right
                else "Incorrect"
            )

            content.append(
                Paragraph(
                    f"<b>Your Answer:</b> "
                    f"{html.escape(selected_text)}",
                    answer_style,
                )
            )

            content.append(
                Paragraph(
                    f"<b>Correct Answer:</b> "
                    f"{html.escape(str(right))}",
                    answer_style,
                )
            )

            content.append(
                Paragraph(
                    f"<b>Result:</b> {result_text}",
                    answer_style,
                )
            )

            content.append(
                Paragraph(
                    f"<b>Explanation:</b> "
                    f"{html.escape(str(question.explanation))}",
                    answer_style,
                )
            )

        elif teacher_version:

            content.append(
                Paragraph(
                    f"<b>Correct Answer:</b> "
                    f"{html.escape(str(correct_option(question)))}",
                    answer_style,
                )
            )

            content.append(
                Paragraph(
                    f"<b>Explanation:</b> "
                    f"{html.escape(str(question.explanation))}",
                    answer_style,
                )
            )

        content.append(Spacer(1, 6 * mm))
        story.append(KeepTogether(content))

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# =========================================================
# QUIZ DISPLAY
# =========================================================

def display_question_header(number, total, question):

    st.markdown(
        f"""
        <div class="question-card">
            <div class="question-number">
                QUESTION {number} OF {total}
            </div>
            <div class="question-text">
                {html.escape(str(question.question))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def display_teacher_quiz(quiz):

    total = len(quiz.questions)

    for number, question in enumerate(quiz.questions, start=1):

        display_question_header(number, total, question)

        for index, option in enumerate(question.options[:4]):
            letter = chr(65 + index)

            st.markdown(
                f"""
                <div class="option-card">
                    <strong>{letter}.</strong>
                    {html.escape(str(option))}
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="answer-card">
                <strong>Correct Answer: </strong>
                {html.escape(str(correct_option(question)))}
                <p>{html.escape(str(question.explanation))}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def display_student_quiz(quiz):

    total = len(quiz.questions)

    if not st.session_state.quiz_submitted:

        st.caption(
            "Select one answer for every question and submit when finished."
        )

        with st.form("take_quiz_form"):

            selected_answers = {}

            for number, question in enumerate(
                quiz.questions,
                start=1,
            ):

                display_question_header(number, total, question)

                selected_answers[number] = st.radio(
                    f"Select your answer for question {number}",
                    question.options,
                    index=None,
                    key=f"answer_{number}",
                )

                st.divider()

            submit_quiz = st.form_submit_button(
                "Submit Quiz",
                type="primary",
                use_container_width=True,
            )

        if submit_quiz:

            unanswered = [
                number
                for number, answer in selected_answers.items()
                if answer is None
            ]

            if unanswered:
                st.warning(
                    f"{len(unanswered)} question(s) are unanswered. "
                    "Please answer all questions."
                )
            else:
                st.session_state.quiz_answers = selected_answers
                st.session_state.quiz_submitted = True
                st.rerun()

    else:

        score = get_score(quiz)
        percentage = (score / total * 100) if total else 0

        st.subheader("Quiz Completed")

        col1, col2, col3 = st.columns(3)

        with col1:
            info_card("Total Questions", total)

        with col2:
            info_card("Correct Answers", score)

        with col3:
            info_card("Final Score", f"{percentage:.1f}%")

        st.progress(percentage / 100)

        if percentage >= 80:
            st.success("Excellent performance! Great work.")
        elif percentage >= 60:
            st.success("Good effort. Keep improving.")
        else:
            st.warning(
                "Keep practicing. Review the explanations below."
            )

        st.divider()
        st.subheader("Answer Review")

        for number, question in enumerate(
            quiz.questions,
            start=1,
        ):

            selected = st.session_state.quiz_answers.get(number)
            right = correct_option(question)

            display_question_header(number, total, question)

            st.write(f"Your answer: {selected}")

            if selected == right:
                st.success(f"Correct answer: {right}")
            else:
                st.error(f"Correct answer: {right}")

            st.info(question.explanation)

        if st.button(
            "Retake Quiz",
            type="primary",
            use_container_width=True,
        ):
            st.session_state.quiz_answers = {}
            st.session_state.quiz_submitted = False
            st.rerun()


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="page-title">AI Quiz Generator</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="page-description">'
    'Create AI-powered assessments, practice questions, '
    'and educational quizzes using your class notes.'
    '</div>',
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

    st.code("GROQ_API_KEY=gsk_your_api_key_here")
    st.stop()


# =========================================================
# CREATE QUIZ
# =========================================================

st.markdown(
    '<div class="section-title">Create a New Assessment</div>',
    unsafe_allow_html=True,
)

notes_available = notes_ready()

if notes_available:
    st.success(
        "Class notes are available. You can generate questions "
        "using your uploaded materials."
    )
else:
    st.info(
        "No class notes available. You can still generate quizzes "
        "using AI knowledge."
    )

with st.form("quiz_creation_form_v2"):

    topic = st.text_input(
        "Quiz Topic",
        placeholder=(
            "e.g. Photosynthesis, Python Programming, "
            "Database Management"
        ),
    )

    st.markdown("#### Quiz Configuration")

    col1, col2 = st.columns(2)

    with col1:

        num_questions = st.slider(
            "Number of Questions",
            min_value=3,
            max_value=10,
            value=5,
        )

        difficulty = st.selectbox(
            "Difficulty Level",
            ["easy", "medium", "hard"],
            index=1,
            format_func=lambda value: value.capitalize(),
        )

    with col2:

        grade = st.text_input(
            "Grade / Class",
            value="Grade 8",
            placeholder="e.g. Grade 8 or BS Software Engineering",
        )

        use_notes = st.checkbox(
            "Use my class notes (RAG)",
            value=notes_available,
            disabled=not notes_available,
            help="Generate questions using your uploaded class notes.",
        )

    generate_button = st.form_submit_button(
        "Generate AI Quiz",
        type="primary",
        use_container_width=True,
    )


# =========================================================
# GENERATE QUIZ
# =========================================================

if generate_button:

    if not topic.strip():
        st.warning("Please enter a quiz topic.")

    elif not grade.strip():
        st.warning("Please enter a grade or class.")

    else:

        try:

            with st.spinner("AI is generating your quiz. Please wait..."):

                new_quiz = generate_quiz(
                    topic.strip(),
                    num_questions,
                    difficulty,
                    grade.strip(),
                    use_notes,
                )

                if not new_quiz or not new_quiz.questions:
                    raise ValueError(
                        "The AI did not return any questions."
                    )

                invalid_questions = [
                    question
                    for question in new_quiz.questions
                    if len(question.options) != 4
                ]

                if invalid_questions:
                    raise ValueError(
                        "The generated quiz contains questions "
                        "without exactly four options. Please try again."
                    )

                st.session_state.quiz = new_quiz
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.quiz_topic = topic.strip()
                st.session_state.quiz_grade = grade.strip()
                st.session_state.quiz_difficulty = difficulty

            st.success("Quiz generated successfully!")

            st.rerun()

        except Exception as error:

            st.error(
                f"Unable to generate the quiz: {error}"
            )


# =========================================================
# CURRENT QUIZ
# =========================================================

quiz = st.session_state.quiz

if quiz:

    st.divider()

    st.markdown(
        '<div class="section-title">Generated Quiz</div>',
        unsafe_allow_html=True,
    )

    st.subheader(quiz.title)

    col1, col2, col3 = st.columns(3)

    with col1:
        info_card("Grade / Class", st.session_state.quiz_grade)

    with col2:
        info_card(
            "Difficulty",
            st.session_state.quiz_difficulty.capitalize(),
        )

    with col3:
        info_card("Questions", len(quiz.questions))

    st.divider()

    # =====================================================
    # ROLE / VIEW CONTROL
    # =====================================================

    st.markdown("### Quiz Access")

    role = st.radio(
        "Select view",
        ["Student", "Teacher"],
        horizontal=True,
        key="quiz_role",
    )

    if role == "Teacher":

        st.info(
            "Teacher view: all questions, correct answers, "
            "and explanations are visible."
        )

        display_teacher_quiz(quiz)

    else:

        st.info(
            "Student view: correct answers remain hidden "
            "until the teacher reviews the quiz."
        )

        display_student_quiz(quiz)

    # =====================================================
    # PDF DOWNLOADS
    # =====================================================

    st.divider()

    st.markdown(
        '<div class="section-title">Download Quiz as PDF</div>',
        unsafe_allow_html=True,
    )

    st.caption(
        "Choose the appropriate PDF version. The student copy "
        "does not contain answers or explanations."
    )

    student_pdf = create_quiz_pdf(
        quiz,
        teacher_version=False,
    )

    teacher_pdf = create_quiz_pdf(
        quiz,
        teacher_version=True,
    )

    filename = safe_filename(quiz.title)

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "Download Student PDF",
            data=student_pdf,
            file_name=f"{filename}_Student.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    with col2:

        st.download_button(
            "Download Teacher PDF",
            data=teacher_pdf,
            file_name=f"{filename}_Teacher.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    # =====================================================
    # RESULT PDF
    # =====================================================

    if st.session_state.quiz_submitted:

        st.divider()
        st.markdown("### Student Result Report")

        result_pdf = create_quiz_pdf(
            quiz,
            result_mode=True,
            answers=st.session_state.quiz_answers,
        )

        st.download_button(
            "Download Student Result PDF",
            data=result_pdf,
            file_name=f"{filename}_Result.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    # =====================================================
    # RESET
    # =====================================================

    st.divider()

    if st.button(
        "Clear Generated Quiz",
        use_container_width=True,
    ):
        reset_quiz()
        st.rerun()

else:

    st.markdown(
        """
        <div class="status-card">
            <strong>No quiz generated yet</strong>
            <p>Enter a topic above and generate your first quiz.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
