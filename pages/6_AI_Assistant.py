
import streamlit as st

import ui
from agent_service import ask_agent
from llm import is_api_key_set


# =========================================================
# SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


# =========================================================
# THEME
# =========================================================

ui.apply_theme()

colors = ui.get_theme_colors()

st.markdown(
    f"""
    <style>

    .ai-page-caption {{
        color: {colors["muted"]} !important;
        font-size: 14px;
        margin-top: -8px;
        margin-bottom: 20px;
    }}

    .ai-welcome {{
        padding: 22px;
        border: 1px solid {colors["border"]};
        border-radius: 12px;
        background: {colors["card"]} !important;
        color: {colors["text"]} !important;
        margin-bottom: 20px;
    }}

    .ai-welcome h3 {{
        color: {colors["text"]} !important;
    }}

    .ai-welcome p {{
        color: {colors["muted"]} !important;
    }}

    .st-key-ai_clear_chat button {{
        width: 100%;
        text-align: center;
        border-radius: 8px;
    }}

    .st-key-ai_quick_prompt_0 button,
    .st-key-ai_quick_prompt_1 button,
    .st-key-ai_quick_prompt_2 button,
    .st-key-ai_quick_prompt_3 button,
    .st-key-ai_quick_prompt_4 button,
    .st-key-ai_quick_prompt_5 button,
    .st-key-ai_welcome_prompt_0 button,
    .st-key-ai_welcome_prompt_1 button,
    .st-key-ai_welcome_prompt_2 button {{
        width: 100%;
        text-align: left;
        justify-content: flex-start;
        border-radius: 8px;
        padding: 0.55rem 0.75rem;
        min-height: 42px;
        white-space: normal;
    }}

    [data-testid="stChatMessage"] {{
        background: {colors["card"]} !important;
        border: 1px solid {colors["border"]} !important;
        border-radius: 12px !important;
    }}

    [data-testid="stChatInput"] {{
        background: {colors["card"]} !important;
        border-color: {colors["border"]} !important;
    }}

    [data-testid="stChatInput"] textarea {{
        background: {colors["input"]} !important;
        color: {colors["text"]} !important;
    }}

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HEADER
# =========================================================

col_title, col_action = st.columns([5, 1])

with col_title:

    st.title("AI Assistant")

    st.markdown(
        """
        <p class="ai-page-caption">
            Ask questions in plain English. The assistant can read and
            update your student, attendance, marks, and notes data.
        </p>
        """,
        unsafe_allow_html=True,
    )

with col_action:

    st.write("")

    if st.button(
        "Clear Chat",
        key="ai_clear_chat",
        use_container_width=True,
    ):

        st.session_state.messages = []
        st.session_state.pending_prompt = None

        st.rerun()


# =========================================================
# API KEY CHECK
# =========================================================

if not is_api_key_set():

    st.error(
        "Missing API Key. Add GROQ_API_KEY to your .env file "
        "and restart the application."
    )

    st.stop()


# =========================================================
# QUICK PROMPTS
# =========================================================

EXAMPLES = [
    "Who was absent today?",
    "Which students have attendance below 80%?",
    "Show Ali Raza's marks",
    "Who has the highest marks in Math?",
    "Mark R005 absent today",
    "What do my notes say about stomata?",
]


# =========================================================
# SIDEBAR QUICK PROMPTS
# =========================================================

with st.sidebar:

    st.subheader("Quick Prompts")

    st.caption("Select a question to run immediately.")

    for index, example in enumerate(EXAMPLES):

        if st.button(
            example,
            key=f"ai_quick_prompt_{index}",
            use_container_width=True,
        ):

            st.session_state.pending_prompt = example

            st.rerun()

    st.divider()

    st.caption(
        f"Messages in session: {len(st.session_state.messages)}"
    )


# =========================================================
# WELCOME SCREEN
# =========================================================

if (
    not st.session_state.messages
    and not st.session_state.pending_prompt
):

    st.markdown(
        """
        <div class="ai-welcome">
            <h3>Welcome to your AI Assistant</h3>
            <p>
                Manage attendance, check student grades, and search
                your class notes using natural language.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("**Try asking:**")

    cols = st.columns(3)

    for index, example in enumerate(EXAMPLES[:3]):

        with cols[index]:

            if st.button(
                example,
                key=f"ai_welcome_prompt_{index}",
                use_container_width=True,
            ):

                st.session_state.pending_prompt = example

                st.rerun()


# =========================================================
# CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# =========================================================
# CHAT INPUT
# =========================================================

chat_input = st.chat_input(
    "Ask about students, attendance, marks, or notes...",
    key="ai_chat_input",
)

prompt = chat_input or st.session_state.pending_prompt


# =========================================================
# PROCESS USER MESSAGE
# =========================================================

if prompt:

    st.session_state.pending_prompt = None

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    with st.chat_message("user"):

        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.status(
            "Processing request...",
            expanded=False,
        ) as status:

            try:

                reply = ask_agent(
                    st.session_state.messages
                )

                status.update(
                    label="Complete",
                    state="complete",
                    expanded=False,
                )

            except Exception as error:

                status.update(
                    label="Request failed",
                    state="error",
                    expanded=True,
                )

                reply = (
                    "**Something went wrong while processing your request.**\n\n"
                    f"`{str(error)}`"
                )

        st.markdown(reply)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": reply,
        }
    )


# =========================================================
# FLOATING AI ASSISTANT
# =========================================================

try:

    from floating_assistant import render_floating_ai_assistant

    render_floating_ai_assistant()

except ImportError:

    pass
