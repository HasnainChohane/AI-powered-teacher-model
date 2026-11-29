"""
Smart Teacher Assistant — PHASE 3: RAG + AI Agent (the complete app)
Run with:   streamlit run Home.py
"""

from datetime import date

import streamlit as st

import config
from attendance_service import get_attendance_by_date
from database import create_tables
from llm import is_api_key_set
from notes_service import list_note_files
from sample_data import load_sample_data
from student_service import get_all_students

st.set_page_config(page_title="Smart Teacher Assistant", page_icon="🎓")
create_tables()

st.title("🎓 Smart Teacher Assistant")
st.caption("Phase 3 — the AI reads your notes (RAG) and helps you as an assistant (Agent).")

# ---------- Quick numbers ---------------------------------------------------
students = get_all_students()
today = get_attendance_by_date(date.today().isoformat())

col1, col2, col3, col4 = st.columns(4)
col1.metric("Students", len(students))
col2.metric("Present today", int((today["status"] == "Present").sum()))
col3.metric("Absent today", int((today["status"] == "Absent").sum()))
col4.metric("Notes files", len(list_note_files()))

# ---------- AI status -------------------------------------------------------
if is_api_key_set():
    st.success(f"AI connected: Groq / `{config.CHAT_MODEL}`")
else:
    st.error("No Groq key found. Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart.")

# ---------- Pages -----------------------------------------------------------
st.subheader("Pages (see the sidebar)")
st.markdown(
    """
- **Students** — add students, import a CSV file, save marks
- **Attendance** — mark daily attendance and see reports
- **Quiz Generator** — 🤖 the AI writes MCQ quizzes (now from your notes too)
- **Assignment Generator** — 🤖 the AI writes homework (now from your notes too)
- **Class Notes** — 📚 upload notes and ask questions about them *(new: RAG)*
- **AI Assistant** — 💬 "Who was absent today?" *(new: Agent + tools)*
"""
)

# ---------- Sample data -----------------------------------------------------
st.subheader("First time here?")
if st.button("Load sample class data (8 students)"):
    added = load_sample_data()
    if added:
        st.success(f"Added {added} students with marks and 5 days of attendance.")
        st.rerun()
    else:
        st.info("Sample data is already loaded.")
st.caption("Then open **Class Notes** and click **Use sample notes** to try RAG.")
