import streamlit as st

from database import create_tables
from llm import is_api_key_set
from notes_service import notes_ready
from quiz_service import correct_option, generate_quiz, quiz_to_text

st.set_page_config(page_title="Quiz Generator", page_icon="❓")
create_tables()
st.title("❓ Quiz Generator")

if not is_api_key_set():
    st.error("No Groq key found. Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart.")
    st.stop()

# ---------- 1. The form -----------------------------------------------------
with st.form("quiz_form"):
    topic = st.text_input("Topic", placeholder="Photosynthesis")
    col1, col2, col3 = st.columns(3)
    num_questions = col1.slider("Questions", 3, 10, 5)
    difficulty = col2.selectbox("Difficulty", ["easy", "medium", "hard"], index=1)
    grade = col3.text_input("Grade", value="Grade 8")
    # NEW in Phase 3: use the teacher's notes (RAG)
    use_notes = st.checkbox("Use my class notes (RAG)", value=notes_ready(), disabled=not notes_ready(),
                            help="Add notes on the Class Notes page first.")
    submitted = st.form_submit_button("Generate quiz", type="primary")

if submitted:
    if not topic.strip():
        st.warning("Please type a topic.")
    else:
        with st.spinner("The AI is writing questions..."):
            try:
                # session_state keeps the quiz when the page reruns (e.g. on a click)
                st.session_state.quiz = generate_quiz(topic, num_questions, difficulty, grade, use_notes)
            except Exception as error:
                st.error(f"The AI could not make the quiz. Please try again.\n\n{error}")

# ---------- 2. Show the quiz ------------------------------------------------
quiz = st.session_state.get("quiz")
if quiz:
    st.subheader(quiz.title)
    teacher_view = st.toggle("Teacher view (show answers)")

    for number, q in enumerate(quiz.questions, start=1):
        st.markdown(f"**Q{number}. {q.question}**")
        choice = st.radio("Choose", q.options, key=f"q{number}", index=None,
                          label_visibility="collapsed")
        right = correct_option(q)

        if teacher_view:
            st.success(f"Answer: {right} — {q.explanation}")
        elif choice == right:
            st.success("Correct! 🎉")
        elif choice:
            st.error("Not quite. Try again!")

    col1, col2 = st.columns(2)
    col1.download_button("⬇️ Student copy", quiz_to_text(quiz, with_answers=False), "quiz.txt")
    col2.download_button("⬇️ With answers", quiz_to_text(quiz, with_answers=True), "quiz_answers.txt")
