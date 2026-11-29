import streamlit as st

import config
import notes_service
from database import create_tables
from llm import is_api_key_set

st.set_page_config(page_title="Class Notes", page_icon="📚")
create_tables()
st.title("📚 Class Notes (RAG)")
st.caption("Add your notes once. The Q&A box, quizzes, assignments and the assistant can all use them.")

# ---------- 1. Add notes (LOAD -> SPLIT -> EMBED -> STORE) -------------------
uploaded_files = st.file_uploader("Upload notes (PDF, TXT or MD)", type=["pdf", "txt", "md"],
                                  accept_multiple_files=True)

col1, col2 = st.columns(2)
add_clicked = col1.button("Add to notes", type="primary", disabled=not uploaded_files)
sample_clicked = col2.button("Use sample notes (Photosynthesis)")

if add_clicked or sample_clicked:
    if sample_clicked:
        files = [(config.SAMPLE_NOTES_FILE.name, config.SAMPLE_NOTES_FILE.read_bytes())]
    else:
        files = [(file.name, file.getvalue()) for file in uploaded_files]

    for file_name, file_bytes in files:
        try:
            notes_service.add_note_file(file_name, file_bytes)
        except Exception as error:
            st.error(f"Could not read {file_name}: {error}")

    with st.spinner("Splitting and embedding the notes (the first time takes about a minute)..."):
        chunks = notes_service.build_index()
    if chunks:
        st.success(f"Notes are ready: {chunks} chunks stored.")

note_files = notes_service.list_note_files()
st.write("**Notes added:**", ", ".join(note_files) if note_files else "none yet")
if note_files and st.button("Delete all notes"):
    notes_service.delete_all_notes()
    st.rerun()

st.divider()

# ---------- 2. Ask the notes (RETRIEVE -> GENERATE) -------------------------
st.subheader("Ask a question about your notes")

if not is_api_key_set():
    st.error("No Groq key found. Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart.")
    st.stop()

question = st.text_input("Question", placeholder="What are the raw materials of photosynthesis?")

if st.button("Ask", disabled=not question.strip()):
    with st.spinner("Searching the notes and thinking..."):
        try:
            answer, chunks = notes_service.answer_from_notes(question)
        except Exception as error:
            st.error(f"Something went wrong. Please try again.\n\n{error}")
            st.stop()
    st.markdown(answer)

    # Show the retrieved chunks, so students can SEE what RAG found
    with st.expander("🔍 Chunks the AI read (the retrieval step)"):
        for number, chunk in enumerate(chunks, start=1):
            st.markdown(f"**Chunk {number}** — from `{chunk.metadata['source']}`")
            st.text(chunk.page_content)
