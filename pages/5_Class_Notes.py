
import os
import html

import streamlit as st

import config
import notes_service
import ui

from llm import is_api_key_set


# =========================================================
# INITIALIZATION
# =========================================================

ui.apply_theme()

dark_mode = (
    st.session_state.get("dashboard_theme", "Light") == "Dark"
)


# =========================================================
# THEME COLORS
# =========================================================

if dark_mode:

    PAGE = "#0E1117"
    CARD = "#171E2B"
    CARD_ALT = "#1D2736"

    TEXT = "#F1F5F9"
    MUTED = "#A0AEC0"

    BORDER = "#303B4D"
    PRIMARY = "#60A5FA"
    PRIMARY_HOVER = "#3B82F6"

    INPUT_BG = "#111827"
    INPUT_TEXT = "#F1F5F9"

    SUCCESS_BG = "#123326"
    SUCCESS_TEXT = "#D1FAE5"
    SUCCESS_BORDER = "#23734E"

    INFO_BG = "#172B43"
    INFO_TEXT = "#DBEAFE"
    INFO_BORDER = "#315B88"

    WARNING_BG = "#302713"
    WARNING_TEXT = "#FEF3C7"
    WARNING_BORDER = "#806326"

    BUTTON_BG = "#243247"
    BUTTON_TEXT = "#F1F5F9"

    HOVER = "#26364D"

else:

    PAGE = "#F7F8FA"
    CARD = "#FFFFFF"
    CARD_ALT = "#F1F5F9"

    TEXT = "#172033"
    MUTED = "#64748B"

    BORDER = "#DCE2EA"
    PRIMARY = "#2563EB"
    PRIMARY_HOVER = "#1D4ED8"

    INPUT_BG = "#FFFFFF"
    INPUT_TEXT = "#172033"

    SUCCESS_BG = "#ECFDF5"
    SUCCESS_TEXT = "#065F46"
    SUCCESS_BORDER = "#A7F3D0"

    INFO_BG = "#EFF6FF"
    INFO_TEXT = "#1E40AF"
    INFO_BORDER = "#BFDBFE"

    WARNING_BG = "#FFFBEB"
    WARNING_TEXT = "#92400E"
    WARNING_BORDER = "#FDE68A"

    BUTTON_BG = "#FFFFFF"
    BUTTON_TEXT = "#172033"

    HOVER = "#EFF6FF"


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    f"""
    <style>

    /* =========================================
       MAIN PAGE
    ========================================= */

    .block-container {{
        max-width: 1450px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }}

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {{
        background: {PAGE} !important;
    }}

    [data-testid="stHeader"] {{
        background: {PAGE} !important;
    }}

    /* =========================================
       PAGE HEADER
    ========================================= */

    .main-title {{
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.8px;
        color: {TEXT} !important;
        margin-bottom: 5px;
    }}

    .subtitle {{
        color: {MUTED} !important;
        font-size: 0.95rem;
        line-height: 1.7;
        margin-bottom: 25px;
    }}

    .section-title {{
        font-size: 1.2rem;
        font-weight: 750;
        color: {TEXT} !important;
        margin-bottom: 5px;
    }}

    .section-description {{
        color: {MUTED} !important;
        font-size: 0.88rem;
        margin-bottom: 18px;
        line-height: 1.6;
    }}

    /* =========================================
       GENERAL TEXT
    ========================================= */

    .stMarkdown,
    .stMarkdown p,
    .stMarkdown li,
    .stMarkdown strong,
    .stMarkdown span {{
        color: {TEXT};
    }}

    [data-testid="stCaptionContainer"] p,
    .stCaption {{
        color: {MUTED} !important;
    }}

    h1, h2, h3, h4, h5, h6 {{
        color: {TEXT} !important;
    }}

    /* =========================================
       CONTAINERS
    ========================================= */

    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: {CARD} !important;
        border-color: {BORDER} !important;
        border-radius: 13px !important;
    }}

    [data-testid="stExpander"] {{
        background: {CARD} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 11px !important;
    }}

    [data-testid="stExpander"] summary {{
        color: {TEXT} !important;
    }}

    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span {{
        color: {TEXT} !important;
    }}

    /* =========================================
       FILE UPLOADER
    ========================================= */

    [data-testid="stFileUploader"] {{
        background: {CARD_ALT} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 12px !important;
        padding: 12px !important;
    }}

    [data-testid="stFileUploader"] section {{
        background: {CARD_ALT} !important;
        border: 1px dashed {PRIMARY} !important;
        border-radius: 10px !important;
    }}

    [data-testid="stFileUploader"] section > div {{
        background: transparent !important;
    }}

    [data-testid="stFileUploader"] label,
    [data-testid="stFileUploader"] label p,
    [data-testid="stFileUploader"] small,
    [data-testid="stFileUploader"] span {{
        color: {TEXT} !important;
    }}

    [data-testid="stFileUploader"] button {{
        background: {BUTTON_BG} !important;
        color: {BUTTON_TEXT} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 8px !important;
        font-weight: 650 !important;
        min-height: 38px !important;
    }}

    [data-testid="stFileUploader"] button:hover {{
        background: {HOVER} !important;
        border-color: {PRIMARY} !important;
        color: {PRIMARY} !important;
    }}

    [data-testid="stFileUploader"] svg {{
        color: {PRIMARY} !important;
        fill: none !important;
    }}

    [data-testid="stFileUploaderFile"] {{
        background: {CARD} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 8px !important;
    }}

    [data-testid="stFileUploaderFile"] span,
    [data-testid="stFileUploaderFile"] p {{
        color: {TEXT} !important;
    }}

    /* =========================================
       TEXT INPUTS
    ========================================= */

    div[data-testid="stTextInput"] input,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stNumberInput"] input {{
        background: {INPUT_BG} !important;
        color: {INPUT_TEXT} !important;
        -webkit-text-fill-color: {INPUT_TEXT} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 9px !important;
        min-height: 42px;
    }}

    div[data-testid="stTextInput"] input::placeholder,
    div[data-testid="stTextArea"] textarea::placeholder {{
        color: {MUTED} !important;
        -webkit-text-fill-color: {MUTED} !important;
        opacity: 1 !important;
    }}

    div[data-testid="stTextInput"] label,
    div[data-testid="stTextArea"] label {{
        color: {TEXT} !important;
    }}

    /* =========================================
       SELECT BOXES
    ========================================= */

    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
        background: {INPUT_BG} !important;
        color: {TEXT} !important;
        border-color: {BORDER} !important;
        border-radius: 9px !important;
    }}

    div[data-testid="stSelectbox"] span {{
        color: {TEXT} !important;
    }}

    div[data-baseweb="popover"],
    div[data-baseweb="menu"] {{
        background: {CARD} !important;
        border: 1px solid {BORDER} !important;
    }}

    div[role="option"] {{
        background: {CARD} !important;
        color: {TEXT} !important;
    }}

    div[role="option"]:hover {{
        background: {HOVER} !important;
    }}

    /* =========================================
       CHECKBOXES AND RADIO BUTTONS
    ========================================= */

    div[data-testid="stCheckbox"] label,
    div[data-testid="stCheckbox"] label p,
    div[data-testid="stRadio"] label,
    div[data-testid="stRadio"] label p {{
        color: {TEXT} !important;
    }}

    div[data-testid="stCheckbox"] svg,
    div[data-testid="stRadio"] svg {{
        color: {PRIMARY} !important;
    }}

    /* =========================================
       BUTTONS
    ========================================= */

    div.stButton > button,
    div.stDownloadButton > button,
    div[data-testid="stFormSubmitButton"] button {{
        background: {BUTTON_BG} !important;
        color: {BUTTON_TEXT} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 9px !important;
        font-weight: 650 !important;
        min-height: 42px;
        transition: all 0.2s ease;
    }}

    div.stButton > button:hover,
    div.stDownloadButton > button:hover,
    div[data-testid="stFormSubmitButton"] button:hover {{
        background: {HOVER} !important;
        color: {PRIMARY} !important;
        border-color: {PRIMARY} !important;
    }}

    /* Primary buttons */

    div.stButton > button[kind="primary"],
    div[data-testid="stFormSubmitButton"] button[kind="primary"] {{
        background: {PRIMARY} !important;
        color: #FFFFFF !important;
        border: 1px solid {PRIMARY} !important;
    }}

    div.stButton > button[kind="primary"]:hover,
    div[data-testid="stFormSubmitButton"] button[kind="primary"]:hover {{
        background: {PRIMARY_HOVER} !important;
        color: #FFFFFF !important;
    }}

    div.stButton > button:disabled {{
        background: {CARD_ALT} !important;
        color: {MUTED} !important;
        border-color: {BORDER} !important;
        opacity: 0.65 !important;
    }}

    div.stButton > button p,
    div.stDownloadButton > button p {{
        color: inherit !important;
    }}

    /* =========================================
       METRICS
    ========================================= */

    div[data-testid="stMetric"] {{
        background: {CARD} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 11px !important;
        padding: 14px !important;
    }}

    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] div {{
        color: {TEXT} !important;
    }}

    /* =========================================
       ALERTS
    ========================================= */

    div[data-testid="stAlert"] {{
        border-radius: 10px !important;
    }}

    /* Success */

    div[data-testid="stAlert"][kind="success"] {{
        background: {SUCCESS_BG} !important;
        border: 1px solid {SUCCESS_BORDER} !important;
    }}

    /* Info */

    div[data-testid="stAlert"][kind="info"] {{
        background: {INFO_BG} !important;
        border: 1px solid {INFO_BORDER} !important;
    }}

    /* Warning */

    div[data-testid="stAlert"][kind="warning"] {{
        background: {WARNING_BG} !important;
        border: 1px solid {WARNING_BORDER} !important;
    }}

    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] span {{
        color: {TEXT} !important;
    }}

    /* =========================================
       CHAT MESSAGES
    ========================================= */

    [data-testid="stChatMessage"] {{
        background: {CARD} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 11px !important;
    }}

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] span {{
        color: {TEXT} !important;
    }}

    /* =========================================
       FORMS
    ========================================= */

    div[data-testid="stForm"] {{
        background: {CARD} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 13px !important;
        padding: 16px !important;
    }}

    /* =========================================
       CODE AND TEXT AREAS
    ========================================= */

    pre, code {{
        background: {CARD_ALT} !important;
        color: {TEXT} !important;
        border-color: {BORDER} !important;
    }}

    /* =========================================
       DIVIDERS
    ========================================= */

    hr {{
        border-color: {BORDER} !important;
    }}

    /* =========================================
       FLOATING AI ASSISTANT BUTTON
    ========================================= */

    .st-key-floating_ai_button {{
        position: fixed !important;
        right: 25px !important;
        bottom: 25px !important;
        width: auto !important;
        z-index: 999999 !important;
    }}

    .st-key-floating_ai_button button {{
        background: {PRIMARY} !important;
        color: #FFFFFF !important;
        border: 1px solid {PRIMARY} !important;
        border-radius: 30px !important;
        padding: 0 22px !important;
        min-height: 48px !important;
        box-shadow: 0 5px 20px rgba(0,0,0,0.25) !important;
    }}

    .st-key-floating_ai_button button p,
    .st-key-floating_ai_button button span {{
        color: #FFFFFF !important;
    }}

    /* =========================================
       FLOATING AI POPUP
    ========================================= */

    .st-key-floating_ai_popup {{
        position: fixed !important;
        right: 25px !important;
        bottom: 90px !important;
        width: min(420px, calc(100vw - 32px)) !important;
        max-height: calc(100vh - 120px) !important;
        overflow-y: auto !important;
        z-index: 999998 !important;
        background: {CARD} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 14px !important;
        padding: 16px !important;
        box-shadow: 0 8px 35px rgba(0,0,0,0.3) !important;
    }}

    .st-key-floating_ai_popup > div {{
        background: {CARD} !important;
    }}

    .st-key-floating_ai_popup p,
    .st-key-floating_ai_popup h1,
    .st-key-floating_ai_popup h2,
    .st-key-floating_ai_popup h3,
    .st-key-floating_ai_popup label {{
        color: {TEXT} !important;
    }}

    .st-key-floating_ai_popup input {{
        background: {INPUT_BG} !important;
        color: {INPUT_TEXT} !important;
        border-color: {BORDER} !important;
    }}

    /* =========================================
       MOBILE
    ========================================= */

    @media (max-width: 600px) {{

        .block-container {{
            padding-left: 1rem;
            padding-right: 1rem;
        }}

        .main-title {{
            font-size: 1.65rem;
        }}

        .st-key-floating_ai_button {{
            right: 15px !important;
            bottom: 15px !important;
        }}

        .st-key-floating_ai_popup {{
            right: 10px !important;
            bottom: 75px !important;
            width: calc(100vw - 20px) !important;
            max-height: calc(100vh - 95px) !important;
        }}

    }}

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# FLOATING AI ASSISTANT
# =========================================================

FLOATING_AI_SYSTEM_PROMPT = """
You are the Smart Teacher Assistant.

You help users with:
- Student management
- Attendance management
- Student marks and academic performance
- Teaching and learning
- Quiz and assignment generation
- Class notes and educational materials
- Programming and educational technology
- Academic management systems

Do not invent student records, marks, attendance, or database information.

If a user asks for information requiring direct database access,
explain that they should open the Full AI Assistant.

Keep answers professional, clear, and concise.
"""


def get_groq_api_key():

    api_key = os.getenv("GROQ_API_KEY")

    if api_key:
        return api_key

    try:
        api_key = st.secrets.get("GROQ_API_KEY")

        if api_key:
            return api_key

    except Exception:
        pass

    return getattr(config, "GROQ_API_KEY", None)


def generate_floating_ai_response(messages):

    from groq import Groq

    api_key = get_groq_api_key()

    if not api_key:
        raise ValueError("GROQ_API_KEY is not configured.")

    client = Groq(api_key=api_key)

    conversation = [
        {
            "role": "system",
            "content": FLOATING_AI_SYSTEM_PROMPT,
        }
    ]

    conversation.extend(messages[-10:])

    response = client.chat.completions.create(
        model=config.CHAT_MODEL,
        messages=conversation,
        temperature=0.3,
    )

    return (
        response.choices[0].message.content
        or "I could not generate a response."
    )


def render_floating_ai_assistant():

    if "floating_ai_open" not in st.session_state:
        st.session_state.floating_ai_open = False

    if "floating_ai_messages" not in st.session_state:
        st.session_state.floating_ai_messages = []

    if st.session_state.floating_ai_open:

        with st.container(key="floating_ai_popup"):

            header_col, close_col = st.columns(
                [5, 1],
                vertical_alignment="center",
            )

            with header_col:
                st.markdown("### AI Assistant")
                st.caption("Smart Teacher Assistant")

            with close_col:

                if st.button(
                    "×",
                    key="floating_ai_close",
                ):
                    st.session_state.floating_ai_open = False
                    st.rerun()

            st.divider()

            if not st.session_state.floating_ai_messages:

                st.markdown(
                    "Welcome! How can I help you?"
                )

                st.caption(
                    "Ask about academics, teaching, programming, "
                    "or student management."
                )

            for message in st.session_state.floating_ai_messages:

                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

            with st.form(
                "floating_ai_form",
                clear_on_submit=True,
            ):

                user_message = st.text_input(
                    "Your message",
                    placeholder="Ask an academic question...",
                    label_visibility="collapsed",
                )

                send_col, clear_col = st.columns([3, 1])

                with send_col:

                    send_button = st.form_submit_button(
                        "Send",
                        type="primary",
                        use_container_width=True,
                    )

                with clear_col:

                    clear_button = st.form_submit_button(
                        "Clear",
                        use_container_width=True,
                    )

            if clear_button:

                st.session_state.floating_ai_messages = []
                st.rerun()

            if send_button:

                if not user_message.strip():

                    st.warning("Please enter a message.")

                elif not get_groq_api_key():

                    st.error(
                        "Groq API key is not configured."
                    )

                else:

                    st.session_state.floating_ai_messages.append(
                        {
                            "role": "user",
                            "content": user_message.strip(),
                        }
                    )

                    try:

                        with st.spinner("Thinking..."):

                            answer = generate_floating_ai_response(
                                st.session_state.floating_ai_messages
                            )

                        st.session_state.floating_ai_messages.append(
                            {
                                "role": "assistant",
                                "content": answer,
                            }
                        )

                    except Exception as error:

                        st.session_state.floating_ai_messages.append(
                            {
                                "role": "assistant",
                                "content": (
                                    "Unable to generate a response.\n\n"
                                    f"{error}"
                                ),
                            }
                        )

                    st.rerun()

            st.divider()

            st.page_link(
                "pages/6_AI_Assistant.py",
                label="Open Full AI Assistant",
                icon=":material/open_in_new:",
                use_container_width=True,
            )

    # Floating button

    with st.container(key="floating_ai_button"):

        button_label = (
            "Close Assistant"
            if st.session_state.floating_ai_open
            else "AI Assistant"
        )

        if st.button(
            button_label,
            key="floating_ai_toggle",
            type="primary",
            icon=":material/chat:",
        ):

            st.session_state.floating_ai_open = (
                not st.session_state.floating_ai_open
            )

            st.rerun()


# =========================================================
# PAGE HEADER
# =========================================================

st.markdown(
    '<div class="main-title">Class Notes</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="subtitle">
        Your AI-powered learning knowledge base. Upload notes once
        and use them across Q&A, quizzes, assignments, and your AI assistant.
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# NOTES UPLOAD
# =========================================================

st.markdown(
    '<div class="section-title">Knowledge Base</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        Upload your learning materials to build your searchable notes library.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.container(border=True):

    st.markdown("#### Upload Learning Materials")

    uploaded_files = st.file_uploader(
        "Choose PDF, TXT or Markdown files",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True,
        key="class_notes_file_uploader",
        help="Upload one or more PDF, TXT or Markdown documents.",
    )

    if uploaded_files:

        st.caption(
            f"{len(uploaded_files)} file(s) selected"
        )

        for file in uploaded_files:

            st.write(
                f"{file.name} · {file.size / 1024:.1f} KB"
            )

    col1, col2 = st.columns(2)

    add_clicked = col1.button(
        "Add to Notes",
        type="primary",
        disabled=not uploaded_files,
        use_container_width=True,
        key="class_notes_add_button",
    )

    sample_clicked = col2.button(
        "Use Sample Notes",
        use_container_width=True,
        key="class_notes_sample_button",
    )


# =========================================================
# PROCESS NOTES
# =========================================================

if add_clicked or sample_clicked:

    if sample_clicked:

        files = [
            (
                config.SAMPLE_NOTES_FILE.name,
                config.SAMPLE_NOTES_FILE.read_bytes(),
            )
        ]

    else:

        files = [
            (file.name, file.getvalue())
            for file in uploaded_files
        ]

    successful_files = 0

    for file_name, file_bytes in files:

        try:

            notes_service.add_note_file(
                file_name,
                file_bytes,
            )

            successful_files += 1

        except Exception as error:

            st.error(
                f"Could not read {file_name}: {error}"
            )

    if successful_files:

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

                    st.warning(
                        "No text chunks were generated."
                    )

            except Exception as error:

                st.error(
                    f"Could not build notes index: {error}"
                )


# =========================================================
# NOTES LIBRARY
# =========================================================

st.divider()

st.markdown(
    '<div class="section-title">Notes Library</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        Manage the notes currently stored in your knowledge base.
    </div>
    """,
    unsafe_allow_html=True,
)

note_files = notes_service.list_note_files() or []

col1, col2 = st.columns([3, 1])

with col1:
    st.markdown("**Stored Notes**")

with col2:
    st.metric("Total Files", len(note_files))

if note_files:

    with st.container(border=True):

        for number, file_name in enumerate(
            note_files,
            start=1,
        ):

            st.markdown(
                f"**{number}.** {html.escape(str(file_name))}",
                unsafe_allow_html=True,
            )

    if st.button(
        "Delete All Notes",
        type="secondary",
        key="class_notes_delete_all",
    ):

        notes_service.delete_all_notes()
        st.rerun()

else:

    st.info(
        "No notes added yet. Upload your first notes above."
    )


# =========================================================
# ASK YOUR NOTES
# =========================================================

st.divider()

st.markdown(
    '<div class="section-title">Ask Your Notes</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        Ask questions and get answers grounded in your uploaded learning materials.
    </div>
    """,
    unsafe_allow_html=True,
)

if not is_api_key_set():

    st.error(
        "No Groq key found. Add GROQ_API_KEY to your .env file and restart."
    )

else:

    with st.container(border=True):

        question = st.text_input(
            "Your Question",
            placeholder="What are the raw materials of photosynthesis?",
            key="class_notes_question",
        )

        ask_clicked = st.button(
            "Ask Question",
            type="primary",
            disabled=not question.strip(),
            use_container_width=True,
            key="class_notes_ask_button",
        )

    if ask_clicked:

        with st.spinner(
            "Searching your notes and generating an answer..."
        ):

            try:

                answer, chunks = notes_service.answer_from_notes(
                    question
                )

            except Exception as error:

                st.error(
                    f"Something went wrong. Please try again.\n\n{error}"
                )

                chunks = None
                answer = None

        if answer is not None:

            st.markdown("### Answer")

            with st.container(border=True):
                st.markdown(answer)

            # Retrieved sources

            with st.expander(
                f"Retrieved Sources — {len(chunks)} chunks",
                expanded=False,
            ):

                for number, chunk in enumerate(
                    chunks,
                    start=1,
                ):

                    source = chunk.metadata.get(
                        "source",
                        "Unknown source",
                    )

                    st.markdown(
                        f"**Chunk {number}** · `{source}`"
                    )

                    st.text(chunk.page_content)

                    if number < len(chunks):
                        st.divider()


# =========================================================
# FLOATING AI ASSISTANT
# =========================================================

render_floating_ai_assistant()
