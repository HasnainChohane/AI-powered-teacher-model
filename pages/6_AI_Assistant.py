import streamlit as st

from agent_service import ask_agent
from database import create_tables
from llm import is_api_key_set

st.set_page_config(page_title="AI Assistant", page_icon="🤖")
create_tables()
st.title("🤖 AI Assistant")
st.caption("Ask in plain English. The assistant uses tools to read and update your real data.")

if not is_api_key_set():
    st.error("No Groq key found. Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart.")
    st.stop()

EXAMPLES = [
    "Who was absent today?",
    "Which students have attendance below 80%?",
    "Show Ali Raza's marks",
    "Who has the highest marks in Math?",
    "Mark R005 absent today",
    "What do my notes say about stomata?",
]

# The chat history lives in session_state so it survives page reruns
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.write("**Try asking:**")
    for example in EXAMPLES:
        st.code(example, language=None)
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

# 1. Show the old messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 2. A new message from the teacher
if prompt := st.chat_input("Ask about students, attendance, marks or notes..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking and using tools..."):
            try:
                reply = ask_agent(st.session_state.messages)
            except Exception as error:
                reply = f"Sorry, something went wrong. Please try again.\n\n`{error}`"
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
