
import streamlit as st

import config
import notes_service
import ui

from llm import is_api_key_set


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>

/* Page header */
.main-title {
    font-size: 2rem;
    font-weight: 750;
    letter-spacing: -0.8px;
    margin-bottom: 4px;
}

.subtitle {
    color: var(--text-color);
    opacity: 0.7;
    font-size: 0.95rem;
    margin-bottom: 25px;
}

.section-title {
    font-size: 1.2rem;
    font-weight: 650;
    margin-bottom: 5px;
}

.section-description {
    opacity: 0.7;
    font-size: 0.88rem;
    margin-bottom: 18px;
}

/* Buttons */
div.stButton > button,
div.stDownloadButton > button {
    border-radius: 9px;
    font-weight: 600;
    min-height: 42px;
}

/* Inputs */
div[data-testid="stFileUploader"] {
    border-radius: 12px;
}

div[data-testid="stTextInput"] input {
    border-radius: 9px;
}

div[data-testid="stExpander"] {
    border-radius: 10px;
}

/* Floating AI Assistant button */
.st-key-floating_ai_button {
    position: fixed !important;
    right: 25px !important;
    bottom: 25px !important;
    width: auto !important;
    z-index: 999999 !important;
}

/* Floating AI popup */
.st-key-floating_ai_popup {
    position: fixed !important;
    right: 25px !important;
    bottom: 90px !important;
    width: min(420px, calc(100vw - 32px)) !important;
    max-height: calc(100vh - 120px) !important;
    overflow-y: auto !important;
    z-index: 999998 !important;
    background: var(--secondary-background-color) !important;
    border: 1px solid rgba(128,128,128,0.3);
    border-radius: 14px !important;
    padding: 16px !important;
    box-shadow: 0 8px 35px rgba(0,0,0,0.25) !important;
}

/* Popup overlay */
.st-key-floating_ai_overlay {
    position: fixed !important;
    inset: 0 !important;
    background: rgba(0,0,0,0.35) !important;
    z-index: 999997 !important;
    pointer-events: none !important;
}

/* Mobile */
@media (max-width: 600px) {

    .st-key-floating_ai_button {
        right: 15px !important;
        bottom: 15px !important;
    }

    .st-key-floating_ai_popup {
        right: 10px !important;
        bottom: 75px !important;
        width: calc(100vw - 20px) !important;
        max-height: calc(100vh - 95px) !important;
    }
}

</style>
""", unsafe_allow_html=True)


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

    import os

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

        with st.container(key="floating_ai_overlay"):
            st.write("")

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
# HEADER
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
        width="stretch",
        key="class_notes_add_button",
    )

    sample_clicked = col2.button(
        "Use Sample Notes",
        width="stretch",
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
                f"**{number}.** {file_name}"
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
            width="stretch",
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
