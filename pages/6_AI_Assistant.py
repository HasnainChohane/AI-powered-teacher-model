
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

dark_mode = (
    st.session_state.get("dashboard_theme", "Light") == "Dark"
)

if dark_mode:
    page_bg = "#0E1117"
    card_bg = "#171E2B"
    card_alt = "#1D2736"
    input_bg = "#111827"
    text_color = "#F1F5F9"
    muted_color = "#A0AEC0"
    border_color = "#303B4D"
    primary_color = "#60A5FA"
    hover_color = "#26364B"
else:
    page_bg = "#F7F8FA"
    card_bg = "#FFFFFF"
    card_alt = "#F1F5F9"
    input_bg = "#FFFFFF"
    text_color = "#172033"
    muted_color = "#64748B"
    border_color = "#DCE2EA"
    primary_color = "#2563EB"
    hover_color = "#EAF1FF"


# =========================================================
# COMPLETE PAGE CSS
# =========================================================

st.markdown(
    f"""
    <style>

    /* =========================================
       MAIN PAGE
    ========================================= */

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {{
        background: {page_bg} !important;
        color: {text_color} !important;
    }}

    [data-testid="stMainBlockContainer"] {{
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
    }}

    /* =========================================
       GLOBAL TEXT VISIBILITY
    ========================================= */

    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4,
    .stApp h5,
    .stApp h6,
    .stApp p,
    .stApp li,
    .stApp label,
    .stApp strong,
    .stApp em {{
        color: {text_color} !important;
    }}

    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {{
        color: {text_color} !important;
    }}

    [data-testid="stMarkdownContainer"] a {{
        color: {primary_color} !important;
    }}

    .ai-page-caption {{
        color: {muted_color} !important;
        font-size: 14px;
        line-height: 1.7;
        margin-top: -8px;
        margin-bottom: 22px;
    }}

    /* =========================================
       WELCOME PANEL
    ========================================= */

    .ai-welcome {{
        padding: 24px;
        border: 1px solid {border_color};
        border-radius: 14px;
        background: {card_bg} !important;
        color: {text_color} !important;
        margin: 12px 0 22px 0;
    }}

    .ai-welcome h3 {{
        color: {text_color} !important;
        margin-top: 0;
        margin-bottom: 10px;
        font-size: 21px;
    }}

    .ai-welcome p {{
        color: {muted_color} !important;
        font-size: 14px;
        line-height: 1.7;
        margin-bottom: 0;
    }}

    /* =========================================
       SIDEBAR
    ========================================= */

    [data-testid="stSidebar"] {{
        background: {card_bg} !important;
        border-right: 1px solid {border_color} !important;
    }}

    [data-testid="stSidebar"] > div {{
        background: {card_bg} !important;
    }}

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span {{
        color: {text_color} !important;
    }}

    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
        color: {muted_color} !important;
    }}

    /* =========================================
       ALL BUTTONS
    ========================================= */

    .stButton > button,
    .stDownloadButton > button,
    .stFormSubmitButton > button {{
        border: 1px solid {border_color} !important;
        border-radius: 9px !important;
        background: {card_bg} !important;
        color: {text_color} !important;
        min-height: 42px;
        font-weight: 500;
        transition: all 0.2s ease;
    }}

    .stButton > button p,
    .stDownloadButton > button p,
    .stFormSubmitButton > button p {{
        color: {text_color} !important;
    }}

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    .stFormSubmitButton > button:hover {{
        border-color: {primary_color} !important;
        color: {primary_color} !important;
        background: {hover_color} !important;
    }}

    .stButton > button:focus {{
        border-color: {primary_color} !important;
        box-shadow: 0 0 0 2px {primary_color}33 !important;
    }}

    /* =========================================
       CLEAR CHAT BUTTON
    ========================================= */

    .st-key-ai_clear_chat button {{
        width: 100%;
        text-align: center;
        border-radius: 9px;
        background: {card_alt} !important;
        color: {text_color} !important;
        border: 1px solid {border_color} !important;
    }}

    .st-key-ai_clear_chat button p {{
        color: {text_color} !important;
    }}

    .st-key-ai_clear_chat button:hover {{
        background: {hover_color} !important;
        border-color: {primary_color} !important;
    }}

    /* =========================================
       QUICK PROMPTS
    ========================================= */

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
        border-radius: 9px;
        padding: 0.55rem 0.75rem;
        min-height: 45px;
        white-space: normal;
        background: {card_bg} !important;
        color: {text_color} !important;
        border: 1px solid {border_color} !important;
    }}

    .st-key-ai_quick_prompt_0 button p,
    .st-key-ai_quick_prompt_1 button p,
    .st-key-ai_quick_prompt_2 button p,
    .st-key-ai_quick_prompt_3 button p,
    .st-key-ai_quick_prompt_4 button p,
    .st-key-ai_quick_prompt_5 button p,
    .st-key-ai_welcome_prompt_0 button p,
    .st-key-ai_welcome_prompt_1 button p,
    .st-key-ai_welcome_prompt_2 button p {{
        color: {text_color} !important;
        white-space: normal !important;
    }}

    .st-key-ai_quick_prompt_0 button:hover,
    .st-key-ai_quick_prompt_1 button:hover,
    .st-key-ai_quick_prompt_2 button:hover,
    .st-key-ai_quick_prompt_3 button:hover,
    .st-key-ai_quick_prompt_4 button:hover,
    .st-key-ai_quick_prompt_5 button:hover,
    .st-key-ai_welcome_prompt_0 button:hover,
    .st-key-ai_welcome_prompt_1 button:hover,
    .st-key-ai_welcome_prompt_2 button:hover {{
        background: {hover_color} !important;
        border-color: {primary_color} !important;
    }}

    /* =========================================
       CHAT MESSAGES
    ========================================= */

    [data-testid="stChatMessage"] {{
        background: {card_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 13px !important;
        padding: 16px !important;
        margin-bottom: 12px;
    }}

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] span,
    [data-testid="stChatMessage"] strong,
    [data-testid="stChatMessage"] h1,
    [data-testid="stChatMessage"] h2,
    [data-testid="stChatMessage"] h3,
    [data-testid="stChatMessage"] h4 {{
        color: {text_color} !important;
        line-height: 1.7;
    }}

    [data-testid="stChatMessage"] code {{
        background: {card_alt} !important;
        color: {text_color} !important;
    }}

    [data-testid="stChatMessage"] pre {{
        background: {input_bg} !important;
        color: {text_color} !important;
        border: 1px solid {border_color} !important;
        border-radius: 9px;
    }}

    [data-testid="stChatMessage"] pre code {{
        color: {text_color} !important;
    }}

    /* =========================================
       NORMAL INPUT FIELDS
    ========================================= */

    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input,
    .stDateInput input,
    .stTimeInput input {{
        background: {input_bg} !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        border: 1px solid {border_color} !important;
        caret-color: {primary_color} !important;
    }}

    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder,
    .stNumberInput input::placeholder {{
        color: {muted_color} !important;
        -webkit-text-fill-color: {muted_color} !important;
        opacity: 1 !important;
    }}

    .stTextInput label,
    .stTextArea label,
    .stNumberInput label,
    .stDateInput label,
    .stTimeInput label {{
        color: {text_color} !important;
    }}

    /* =========================================
       SELECT BOXES AND DROPDOWNS
    ========================================= */

    [data-baseweb="select"] > div {{
        background: {input_bg} !important;
        border-color: {border_color} !important;
    }}

    [data-baseweb="select"] *,
    [data-baseweb="popover"] *,
    [data-baseweb="menu"] * {{
        color: {text_color} !important;
    }}

    [data-baseweb="popover"],
    [data-baseweb="menu"] {{
        background: {card_bg} !important;
    }}

    /* =========================================
       CHECKBOXES AND RADIO BUTTONS
    ========================================= */

    [data-testid="stCheckbox"] label,
    [data-testid="stRadio"] label,
    [data-testid="stToggle"] label {{
        color: {text_color} !important;
    }}

    /* =========================================
       CHAT INPUT - TEXT VISIBILITY FIX
    ========================================= */

    [data-testid="stChatInput"] {{
        background: {card_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 18px !important;
        padding: 7px 10px !important;
        box-shadow: 0 5px 22px rgba(0, 0, 0, 0.10) !important;
        transition: all 0.2s ease !important;
    }}

    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] > div > div {{
        background-color: {input_bg} !important;
    }}

    /* Actual textarea where user types */
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] textarea:focus,
    [data-testid="stChatInput"] textarea:hover,
    [data-testid="stChatInput"] textarea:active {{
        background-color: {input_bg} !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        caret-color: {primary_color} !important;
        opacity: 1 !important;
        font-size: 16px !important;
        line-height: 1.6 !important;
        padding: 10px 12px !important;
        font-family: inherit !important;
    }}

    /* Placeholder */
    [data-testid="stChatInput"] textarea::placeholder {{
        color: {muted_color} !important;
        -webkit-text-fill-color: {muted_color} !important;
        opacity: 1 !important;
    }}

    /* BaseWeb textarea wrapper */
    [data-testid="stChatInput"] [data-baseweb="textarea"] {{
        background-color: {input_bg} !important;
        border: none !important;
    }}

    [data-testid="stChatInput"] [data-baseweb="textarea"] textarea {{
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
    }}

    /* Chat input focus */
    [data-testid="stChatInput"]:focus-within {{
        border-color: {primary_color} !important;
        box-shadow: 0 0 0 3px {primary_color}22 !important;
    }}

    /* Send button */
    [data-testid="stChatInput"] button {{
        background: {primary_color} !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 11px !important;
        min-width: 38px !important;
        min-height: 38px !important;
        transition: all 0.2s ease !important;
    }}

    [data-testid="stChatInput"] button svg {{
        color: #FFFFFF !important;
        stroke: #FFFFFF !important;
    }}

    [data-testid="stChatInput"] button:hover {{
        filter: brightness(1.08);
        transform: scale(1.04);
    }}

    /* =========================================
       BOTTOM FOOTER / INPUT AREA
    ========================================= */

    [data-testid="stBottom"] {{
        background: {page_bg} !important;
        border-top: 1px solid {border_color} !important;
        padding: 12px 0 18px 0 !important;
    }}

    [data-testid="stBottom"] > div {{
        background: {page_bg} !important;
    }}

    [data-testid="stBottomBlockContainer"] {{
        background: {page_bg} !important;
        padding-top: 10px !important;
        padding-bottom: 12px !important;
        max-width: 900px !important;
    }}

    [data-testid="stChatInputContainer"] {{
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
    }}

    /* =========================================
       STATUS / PROCESSING
    ========================================= */

    [data-testid="stStatusWidget"] {{
        background: {card_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 10px;
    }}

    [data-testid="stStatusWidget"] p,
    [data-testid="stStatusWidget"] span {{
        color: {text_color} !important;
    }}

    /* =========================================
       ALERTS
    ========================================= */

    [data-testid="stAlert"] {{
        background: {card_bg} !important;
        border-radius: 10px !important;
        border: 1px solid {border_color} !important;
    }}

    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span {{
        color: {text_color} !important;
    }}

    /* =========================================
       EXPANDERS
    ========================================= */

    [data-testid="stExpander"] {{
        background: {card_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 10px !important;
    }}

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary span,
    [data-testid="stExpander"] p {{
        color: {text_color} !important;
    }}

    /* =========================================
       CAPTIONS
    ========================================= */

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {{
        color: {muted_color} !important;
    }}

    /* =========================================
       DATA TABLES
    ========================================= */

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {{
        color: {text_color} !important;
    }}

    /* =========================================
       DIVIDERS
    ========================================= */

    hr {{
        border-color: {border_color} !important;
    }}

    /* =========================================
       HIDE DEFAULT FOOTER
    ========================================= */

    footer {{
        visibility: hidden;
    }}

    /* =========================================
       RESPONSIVE
    ========================================= */

    @media (max-width: 768px) {{

        [data-testid="stMainBlockContainer"] {{
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }}

        .ai-welcome {{
            padding: 17px;
        }}

        .ai-page-caption {{
            font-size: 13px;
        }}

        [data-testid="stBottomBlockContainer"] {{
            padding-left: 12px !important;
            padding-right: 12px !important;
        }}

        [data-testid="stChatInput"] {{
            border-radius: 14px !important;
        }}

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
