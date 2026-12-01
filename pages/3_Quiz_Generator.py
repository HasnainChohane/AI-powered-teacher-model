
import streamlit as st

from database import create_tables
from llm import is_api_key_set
from notes_service import notes_ready
from quiz_service import correct_option, generate_quiz, quiz_to_text


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="Q",
    layout="wide",
)

create_tables()

# =========================================================
# SESSION STATE
# =========================================================

if "quiz" not in st.session_state:
    st.session_state.quiz = None

if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}

if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>
    .block-container {
        max-width: 1450px;
        padding-top: 1.8rem;
        padding-bottom: 3rem;
    }

    .page-title {
        font-size: 31px;
        font-weight: 800;
        margin-bottom: 4px;
    }

    .page-description {
        font-size: 14px;
        opacity: 0.65;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 20px;
        font-weight: 750;
        margin: 15px 0;
    }

    .info-card {
        padding: 18px;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,.2);
        background: var(--secondary-background-color);
        min-height: 105px;
    }

    .info-label {
        font-size: 13px;
        opacity: .7;
    }

    .info-value {
        font-size: 25px;
        font-weight: 750;
        margin-top: 8px;
    }

    .question-card {
        padding: 18px;
        border: 1px solid rgba(128,128,128,.2);
        border-radius: 12px;
        background: var(--secondary-background-color);
        margin-bottom: 12px;
    }

    .question-number {
        font-size: 12px;
        font-weight: 700;
        opacity: .65;
        margin-bottom: 8px;
    }

    .question-text {
        font-size: 17px;
        font-weight: 650;
        line-height: 1.5;
    }

    .status-card {
        padding: 22px;
        text-align: center;
        border: 1px solid rgba(128,128,128,.2);
        border-radius: 12px;
        background: var(--secondary-background-color);
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 42px;
    }

    div[data-testid="stRadio"] {
        padding-top: 5px;
    }

    div[data-testid="stTabs"] button {
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def info_card(label, value):
    st.markdown(
        f"""
        <div class="info-card">
            <div class="info-label">{label}</div>
            <div class="info-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def reset_quiz():
    st.session_state.quiz = None
    st.session_state.quiz_answers = {}
    st.session_state.quiz_submitted = False


def get_score(quiz):
    score = 0

    for number, question in enumerate(quiz.questions, start=1):
        selected = st.session_state.quiz_answers.get(number)

        if selected == correct_option(question):
            score += 1

    return score


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="page-title">AI Quiz Generator</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="page-description">Create AI-powered assessments, practice questions, and educational quizzes using your class notes.</div>',
    unsafe_allow_html=True,
)


# =========================================================
# API CHECK
# =========================================================

if not is_api_key_set():

    st.error(
        "Groq API key not found. Add GROQ_API_KEY to your .env file and restart the application."
    )

    st.code("GROQ_API_KEY=gsk_your_api_key_here")

    st.stop()


# =========================================================
# MAIN TABS
# =========================================================

tab_create, tab_quiz, tab_results = st.tabs([
    "Create Quiz",
    "Take Quiz",
    "Results & Downloads",
])


# =========================================================
# 1. CREATE QUIZ
# =========================================================

with tab_create:

    st.markdown(
        '<div class="section-title">Create a New Assessment</div>',
        unsafe_allow_html=True,
    )

    notes_available = notes_ready()

    if notes_available:
        st.success("Class notes are available. You can use RAG to generate questions from your materials.")
    else:
        st.info("No class notes available. You can still generate quizzes using AI knowledge.")

    with st.form("quiz_form"):

        topic = st.text_input(
            "Quiz Topic",
            placeholder="e.g. Photosynthesis, Python Programming, Database Management",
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
                format_func=lambda x: x.capitalize(),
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

        st.divider()

        submitted = st.form_submit_button(
            "Generate AI Quiz",
            type="primary",
            use_container_width=True,
        )

    if submitted:

        if not topic.strip():
            st.warning("Please enter a quiz topic.")

        elif not grade.strip():
            st.warning("Please enter a grade or class.")

        else:

            with st.spinner("AI is generating your quiz. Please wait..."):

                try:

                    new_quiz = generate_quiz(
                        topic.strip(),
                        num_questions,
                        difficulty,
                        grade.strip(),
                        use_notes,
                    )

                    if not new_quiz or not new_quiz.questions:
                        st.error("The AI did not return any questions. Please try again.")

                    else:

                        st.session_state.quiz = new_quiz
                        st.session_state.quiz_answers = {}
                        st.session_state.quiz_submitted = False

                        st.success("Quiz generated successfully!")

                        st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to generate the quiz.\n\n{error}"
                    )

    if st.session_state.quiz:

        st.divider()

        st.markdown("#### Current Quiz")

        st.write(st.session_state.quiz.title)

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Create Another Quiz", use_container_width=True):
                reset_quiz()
                st.rerun()

        with col2:
            if st.button("Open Current Quiz", use_container_width=True):
                st.info("Select the Take Quiz tab above.")


# =========================================================
# 2. TAKE QUIZ
# =========================================================

with tab_quiz:

    quiz = st.session_state.quiz

    if not quiz:

        st.info("No quiz available. Generate a quiz first.")

    else:

        st.markdown(
            f'<div class="section-title">{quiz.title}</div>',
            unsafe_allow_html=True,
        )

        total_questions = len(quiz.questions)

        teacher_view = st.toggle(
            "Teacher Mode — Reveal correct answers and explanations",
            value=False,
        )

        if teacher_view:

            for number, question in enumerate(quiz.questions, start=1):

                st.markdown(
                    f"""
                    <div class="question-card">
                        <div class="question-number">QUESTION {number}</div>
                        <div class="question-text">{question.question}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                for option in question.options:
                    st.write(f"• {option}")

                st.success(
                    f"Correct Answer: {correct_option(question)}"
                )

                st.info(question.explanation)

                st.divider()

        else:

            if not st.session_state.quiz_submitted:

                answered = sum(
                    1
                    for number in range(1, total_questions + 1)
                    if st.session_state.quiz_answers.get(number) is not None
                )

                st.progress(answered / total_questions)

                st.caption(
                    f"{answered} of {total_questions} questions answered"
                )

                with st.form("take_quiz_form"):

                    selected_answers = {}

                    for number, question in enumerate(
                        quiz.questions,
                        start=1,
                    ):

                        st.markdown(
                            f"""
                            <div class="question-card">
                                <div class="question-number">QUESTION {number} OF {total_questions}</div>
                                <div class="question-text">{question.question}</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                        selected_answers[number] = st.radio(
                            "Select your answer",
                            question.options,
                            index=None,
                            key=f"answer_{number}",
                            label_visibility="collapsed",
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
                            f"Please answer all questions. "
                            f"{len(unanswered)} question(s) are unanswered."
                        )

                    else:

                        st.session_state.quiz_answers = selected_answers
                        st.session_state.quiz_submitted = True

                        st.rerun()

            else:

                score = get_score(quiz)
                percentage = score / total_questions * 100

                st.markdown("### Quiz Completed")

                col1, col2, col3 = st.columns(3)

                with col1:
                    info_card("Total Questions", total_questions)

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
                    st.warning("Keep practicing. Review the explanations below.")

                st.divider()

                st.markdown("### Answer Review")

                for number, question in enumerate(
                    quiz.questions,
                    start=1,
                ):

                    selected = st.session_state.quiz_answers.get(number)
                    right = correct_option(question)

                    st.markdown(f"**Question {number}. {question.question}**")

                    st.write(f"Your answer: {selected}")

                    if selected == right:
                        st.success(f"Correct: {right}")
                    else:
                        st.error(f"Correct answer: {right}")

                    st.info(question.explanation)

                    st.divider()

                if st.button(
                    "Retake Quiz",
                    type="primary",
                    use_container_width=True,
                ):

                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                    st.rerun()


# =========================================================
# 3. RESULTS AND DOWNLOADS
# =========================================================

with tab_results:

    quiz = st.session_state.quiz

    if not quiz:

        st.info("Generate a quiz to access downloads and results.")

    else:

        st.markdown("### Quiz Downloads")

        st.write(quiz.title)

        student_text = quiz_to_text(
            quiz,
            with_answers=False,
        )

        teacher_text = quiz_to_text(
            quiz,
            with_answers=True,
        )

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                "Download Student Quiz",
                data=student_text,
                file_name="student_quiz.txt",
                mime="text/plain",
                use_container_width=True,
            )

        with col2:

            st.download_button(
                "Download Teacher Answer Key",
                data=teacher_text,
                file_name="teacher_answer_key.txt",
                mime="text/plain",
                use_container_width=True,
            )

        st.divider()

        if st.session_state.quiz_submitted:

            score = get_score(quiz)
            total = len(quiz.questions)

            result_data = pd.DataFrame([
                {
                    "Question": number,
                    "Question Text": question.question,
                    "Student Answer": st.session_state.quiz_answers.get(number),
                    "Correct Answer": correct_option(question),
                    "Result": (
                        "Correct"
                        if st.session_state.quiz_answers.get(number)
                        == correct_option(question)
                        else "Incorrect"
                    ),
                }
                for number, question in enumerate(
                    quiz.questions,
                    start=1,
                )
            ])

            st.markdown("### Student Result")

            st.metric(
                "Final Score",
                f"{score}/{total}",
            )

            st.download_button(
                "Download Result Report",
                data=result_data.to_csv(index=False).encode("utf-8"),
                file_name="quiz_result.csv",
                mime="text/csv",
                use_container_width=True,
            )

        else:

            st.info("Complete the quiz to generate a student result report.")
