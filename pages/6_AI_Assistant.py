import streamlit as st

from agent_service import ask_agent
from database import create_tables
from llm import is_api_key_set

st.set_page_config(
    page_title="AI Assistant",
    layout="wide",
    initial_sidebar_state="expanded",
)
create_tables()

# Custom CSS for clean button alignment
st.markdown(
    """
    <style>
    .stButton > button {
        width: 100%;
        text-align: left;
        justify-content: flex-start;
        border-radius: 6px;
        padding: 0.45rem 0.75rem;
        font-size: 0.9rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header Section
col_title, col_action = st.columns([5, 1])
with col_title:
    st.title("AI Assistant")
    st.caption("Ask in plain English. The assistant uses tools to read and update your real data.")
with col_action:
    st.write("")
    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if not is_api_key_set():
    st.error("Missing API Key: Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart the app.")
    st.stop()

EXAMPLES = [
    "Who was absent today?",
    "Which students have attendance below 80%?",
    "Show Ali Raza's marks",
    "Who has the highest marks in Math?",
    "Mark R005 absent today",
    "What do my notes say about stomata?",
]

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# Sidebar with clickable quick prompts
with st.sidebar:
    st.subheader("Quick Prompts")
    st.caption("Select a question to run immediately:")
    for example in EXAMPLES:
        if st.button(example, key=f"btn_{example}"):
            st.session_state.pending_prompt = example

    st.divider()
    st.caption(f"Messages in session: **{len(st.session_state.messages)}**")

# Welcome Screen when chat is empty
if not st.session_state.messages and not st.session_state.pending_prompt:
    with st.container(border=True):
        st.markdown("### Welcome")
        st.write(
            "Manage attendance, check student grades, or query your class notes. "
            "Enter a question below or select a prompt from the sidebar."
        )
        cols = st.columns(3)
        for idx, example in enumerate(EXAMPLES[:3]):
            with cols[idx]:
                if st.button(example, key=f"card_{example}"):
                    st.session_state.pending_prompt = example
                    st.rerun()

# Render chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle input from either chat box or clicked example button
chat_input = st.chat_input("Ask about students, attendance, marks, or notes...")
prompt = chat_input or st.session_state.pending_prompt

if prompt:
    st.session_state.pending_prompt = None
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.status("Processing request...", expanded=False) as status:
            try:
                reply = ask_agent(st.session_state.messages)
                status.update(label="Complete", state="complete", expanded=False)
            except Exception as error:
                status.update(label="Error", state="error", expanded=True)
                reply = f"**Error:**\n\n`{error}`"
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
