
import streamlit as st

import config
import notes_service
from database import create_tables
from llm import is_api_key_set

st.set_page_config(
    page_title="Class Notes | RAG",
    layout="wide"
)

create_tables()

# ---------------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------------
st.markdown("""
<style>
    .main-title {
        font-size: 2rem;
        font-weight: 750;
        letter-spacing: -0.8px;
        margin-bottom: 4px;
    }

    .subtitle {
        color: #9299a5;
        font-size: 0.95rem;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 1.2rem;
        font-weight: 650;
        margin-bottom: 5px;
    }

    .section-description {
        color: #9299a5;
        font-size: 0.88rem;
        margin-bottom: 18px;
    }

    div.stButton > button,
    div.stDownloadButton > button {
        border-radius: 9px;
        font-weight: 600;
        min-height: 42px;
    }

    div[data-testid="stFileUploader"] {
        border-radius: 12px;
    }

    div[data-testid="stTextInput"] input {
        border-radius: 9px;
    }

    div[data-testid="stExpander"] {
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------
st.markdown(
    '<div class="main-title">Class Notes</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your AI-powered learning knowledge base. Upload notes once and use them across Q&A, quizzes, assignments, and your AI assistant.</div>',
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# NOTES UPLOAD
# ---------------------------------------------------------
st.markdown(
    '<div class="section-title">Knowledge Base</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">Upload your learning materials to build your searchable notes library.</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    st.markdown("#### Upload Learning Materials")

    uploaded_files = st.file_uploader(
        "Choose PDF, TXT or Markdown files",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.caption(f"{len(uploaded_files)} file(s) selected")

        for file in uploaded_files:
            st.write(
                f"{file.name} · {file.size / 1024:.1f} KB"
            )

    col1, col2 = st.columns(2)

    add_clicked = col1.button(
        "Add to Notes",
        type="primary",
        disabled=not uploaded_files,
        width="stretch"
    )

    sample_clicked = col2.button(
        "Use Sample Notes",
        width="stretch"
    )


# ---------------------------------------------------------
# PROCESS NOTES
# ---------------------------------------------------------
if add_clicked or sample_clicked:

    if sample_clicked:
        files = [
            (
                config.SAMPLE_NOTES_FILE.name,
                config.SAMPLE_NOTES_FILE.read_bytes()
            )
        ]
    else:
        files = [
            (file.name, file.getvalue())
            for file in uploaded_files
        ]

    for file_name, file_bytes in files:
        try:
            notes_service.add_note_file(file_name, file_bytes)
        except Exception as error:
            st.error(f"Could not read {file_name}: {error}")

    with st.spinner(
        "Processing notes: splitting text, generating embeddings and building index..."
    ):
        try:
            chunks = notes_service.build_index()

            if chunks:
                st.success(
                    f"Notes are ready. {chunks} chunks stored successfully."
                )
            else:
                st.warning("No text chunks were generated.")

        except Exception as error:
            st.error(f"Could not build notes index: {error}")


# ---------------------------------------------------------
# NOTES LIBRARY
# ---------------------------------------------------------
st.divider()

st.markdown(
    '<div class="section-title">Notes Library</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">Manage the notes currently stored in your knowledge base.</div>',
    unsafe_allow_html=True
)

note_files = notes_service.list_note_files()

col1, col2 = st.columns([3, 1])

with col1:
    st.markdown("**Stored Notes**")

with col2:
    st.metric("Total Files", len(note_files))

if note_files:

    with st.container(border=True):
        for number, file_name in enumerate(note_files, start=1):
            st.markdown(f"**{number}.** {file_name}")

    if st.button("Delete All Notes", type="secondary"):
        notes_service.delete_all_notes()
        st.rerun()

else:
    st.info("No notes added yet. Upload your first notes above.")


# ---------------------------------------------------------
# ASK YOUR NOTES
# ---------------------------------------------------------
st.divider()

st.markdown(
    '<div class="section-title">Ask Your Notes</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">Ask questions and get answers grounded in your uploaded learning materials.</div>',
    unsafe_allow_html=True
)

if not is_api_key_set():
    st.error(
        "No Groq key found. Add `GROQ_API_KEY=gsk_...` "
        "to your `.env` file and restart."
    )
    st.stop()

with st.container(border=True):

    question = st.text_input(
        "Your Question",
        placeholder="What are the raw materials of photosynthesis?"
    )

    ask_clicked = st.button(
        "Ask Question",
        type="primary",
        disabled=not question.strip(),
        width="stretch"
    )

if ask_clicked:

    with st.spinner("Searching your notes and generating an answer..."):
        try:
            answer, chunks = notes_service.answer_from_notes(question)

        except Exception as error:
            st.error(
                f"Something went wrong. Please try again.\n\n{error}"
            )
            st.stop()

    st.markdown("### Answer")

    with st.container(border=True):
        st.markdown(answer)

    # -----------------------------------------------------
    # RETRIEVED CHUNKS
    # -----------------------------------------------------
    with st.expander(
        f"Retrieved Sources — {len(chunks)} chunks",
        expanded=False
    ):

        for number, chunk in enumerate(chunks, start=1):

            source = chunk.metadata["source"]

            st.markdown(
                f"**Chunk {number}** · `{source}`"
            )

            st.text(chunk.page_content)

            if number < len(chunks):
                st.divider()
