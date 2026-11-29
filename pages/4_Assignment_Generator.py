import streamlit as st

from assignment_service import ASSIGNMENT_TYPES, generate_assignment
from database import create_tables
from llm import is_api_key_set
from notes_service import notes_ready

st.set_page_config(page_title="Assignment Generator", page_icon="📝")
create_tables()
st.title("📝 Assignment Generator")

if not is_api_key_set():
    st.error("No Groq key found. Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart.")
    st.stop()

# ---------- 1. The form -----------------------------------------------------
with st.form("assignment_form"):
    topic = st.text_input("Topic", placeholder="Factors affecting photosynthesis")
    col1, col2, col3 = st.columns(3)
    assignment_type = col1.selectbox("Type", ASSIGNMENT_TYPES)
    grade = col2.text_input("Grade", value="Grade 8")
    num_tasks = col3.slider("Tasks", 1, 10, 5)
    instructions = st.text_area("Extra instructions (optional)",
                                placeholder="Include one real-life example question")
    # NEW in Phase 3: use the teacher's notes (RAG)
    use_notes = st.checkbox("Use my class notes (RAG)", value=notes_ready(), disabled=not notes_ready(),
                            help="Add notes on the Class Notes page first.")
    submitted = st.form_submit_button("Generate assignment", type="primary")

if submitted:
    if not topic.strip():
        st.warning("Please type a topic.")
    else:
        with st.spinner("The AI is writing the assignment..."):
            try:
                st.session_state.assignment = generate_assignment(
                    topic, assignment_type, grade, num_tasks, instructions, use_notes
                )
            except Exception as error:
                st.error(f"The AI could not write the assignment. Please try again.\n\n{error}")

# ---------- 2. Show the assignment ------------------------------------------
assignment = st.session_state.get("assignment")
if assignment:
    st.markdown(assignment)
    st.download_button("⬇️ Download (Markdown)", assignment, "assignment.md")
