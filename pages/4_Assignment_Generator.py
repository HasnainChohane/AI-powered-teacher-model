
import streamlit as st

from assignment_service import ASSIGNMENT_TYPES, generate_assignment
from database import create_tables
from llm import is_api_key_set
from notes_service import notes_ready


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Assignment Generator",
    page_icon="📝",
    layout="wide"
)

create_tables()


# ---------------------------------------------------------
# CUSTOM STYLING
# ---------------------------------------------------------
st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .sub-header {
        color: #8b949e;
        font-size: 1rem;
        margin-bottom: 25px;
    }

    .info-card {
        padding: 18px;
        border: 1px solid rgba(128,128,128,0.25);
        border-radius: 12px;
        margin-bottom: 15px;
    }

    .section-title {
        font-size: 1.15rem;
        font-weight: 650;
        margin-bottom: 12px;
    }

    div.stButton > button,
    div.stDownloadButton > button {
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------
st.markdown(
    '<div class="main-header">Assignment Generator</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="sub-header">Create structured, topic-based assignments using AI and your class notes.</div>',
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# API CHECK
# ---------------------------------------------------------
if not is_api_key_set():
    st.error(
        "Groq API key not found. Add `GROQ_API_KEY=gsk_...` "
        "to your `.env` file and restart the application."
    )
    st.stop()


# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------
if "assignment" not in st.session_state:
    st.session_state.assignment = None

if "assignment_details" not in st.session_state:
    st.session_state.assignment_details = None


# ---------------------------------------------------------
# ASSIGNMENT GENERATION FORM
# ---------------------------------------------------------
st.markdown("### Assignment Settings")

with st.container(border=True):
    with st.form("assignment_form"):

        topic = st.text_input(
            "Assignment Topic",
            placeholder="Example: Factors affecting photosynthesis"
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            assignment_type = st.selectbox(
                "Assignment Type",
                ASSIGNMENT_TYPES
            )

        with col2:
            grade = st.text_input(
                "Class / Grade",
                value="Grade 8"
            )

        with col3:
            num_tasks = st.slider(
                "Number of Tasks",
                min_value=1,
                max_value=10,
                value=5
            )

        instructions = st.text_area(
            "Additional Instructions",
            placeholder="Example: Include real-life examples, short questions, and one critical-thinking question.",
            height=100
        )

        st.divider()

        rag_available = notes_ready()

        use_notes = st.checkbox(
            "Use my class notes (RAG)",
            value=rag_available,
            disabled=not rag_available,
            help="Use uploaded class notes as additional context for assignment generation."
        )

        if rag_available:
            st.caption("Your class notes are available for assignment generation.")
        else:
            st.caption("No class notes found. Add notes from the Class Notes page to enable this option.")

        submitted = st.form_submit_button(
            "Generate Assignment",
            type="primary",
            width="stretch"
        )


# ---------------------------------------------------------
# GENERATE ASSIGNMENT
# ---------------------------------------------------------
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
                    use_notes
                )

                if not result or not str(result).strip():
                    st.error("The AI returned an empty assignment. Please try again.")
                else:
                    st.session_state.assignment = result

                    st.session_state.assignment_details = {
                        "topic": topic.strip(),
                        "type": assignment_type,
                        "grade": grade.strip(),
                        "tasks": num_tasks
                    }

                    st.success("Assignment generated successfully.")

            except Exception as error:
                st.error(
                    "The AI could not generate the assignment. "
                    "Please try again."
                )
                st.exception(error)


# ---------------------------------------------------------
# ASSIGNMENT PREVIEW
# ---------------------------------------------------------
assignment = st.session_state.assignment
details = st.session_state.assignment_details

if assignment:

    st.divider()

    st.markdown("## Generated Assignment")

    if details:
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Assignment Type", details["type"])

        with col2:
            st.metric("Class / Grade", details["grade"])

        with col3:
            st.metric("Total Tasks", details["tasks"])

        st.caption(f"Topic: {details['topic']}")

    tab_preview, tab_source = st.tabs(
        ["Assignment Preview", "Markdown Source"]
    )

    with tab_preview:
        st.markdown(
            '<div class="section-title">Assignment Content</div>',
            unsafe_allow_html=True
        )

        st.markdown(assignment)

    with tab_source:
        st.code(
            assignment,
            language="markdown"
        )

    st.divider()

    st.markdown("### Download Assignment")

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "Download Markdown",
            data=assignment,
            file_name="assignment.md",
            mime="text/markdown",
            width="stretch"
        )

    with col2:
        st.download_button(
            "Download Text",
            data=assignment,
            file_name="assignment.txt",
            mime="text/plain",
            width="stretch"
        )

    if st.button("Clear Assignment", width="stretch"):
        st.session_state.assignment = None
        st.session_state.assignment_details = None
        st.rerun()

else:
    st.info(
        "Your generated assignment will appear here. "
        "Enter a topic and configure the settings to get started."
    )
