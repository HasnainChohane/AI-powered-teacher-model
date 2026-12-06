
import streamlit as st
import html


# =========================================================
# THEME COLORS
# =========================================================

def get_theme_colors():

    theme = st.session_state.get("dashboard_theme", "Light")

    if theme == "Dark":
        return {
            "background": "#0E1117",
            "secondary": "#161B26",
            "card": "#1B2230",
            "sidebar": "#111827",
            "text": "#F1F5F9",
            "muted": "#A0AEC0",
            "border": "#303B4D",
            "primary": "#60A5FA",
            "primary_hover": "#3B82F6",
            "success": "#34D399",
            "warning": "#FBBF24",
            "danger": "#F87171",
            "input": "#202938",
            "button": "#202938",
            "button_text": "#F1F5F9",
            "button_hover": "#29364A",
        }

    return {
        "background": "#F8FAFC",
        "secondary": "#FFFFFF",
        "card": "#FFFFFF",
        "sidebar": "#FFFFFF",
        "text": "#172033",
        "muted": "#64748B",
        "border": "#E2E8F0",
        "primary": "#2563EB",
        "primary_hover": "#1D4ED8",
        "success": "#059669",
        "warning": "#D97706",
        "danger": "#DC2626",
        "input": "#FFFFFF",
        "button": "#FFFFFF",
        "button_text": "#172033",
        "button_hover": "#F1F5F9",
    }


# =========================================================
# APPLY THEME
# =========================================================

def apply_theme():

    colors = get_theme_colors()

    dark = st.session_state.get("dashboard_theme", "Light") == "Dark"

    st.markdown(
        f"""
        <style>
                /* =================================================
           AI ASSISTANT DIALOG / MODAL FIX
        ================================================= */

        [data-testid="stDialog"] [role="dialog"],
        div[data-modal-container="true"] div[role="dialog"] {{
            background-color: #FFFFFF !important;
            color: #172033 !important;
            border-radius: 16px !important;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.25) !important;
            opacity: 1 !important;
        }}

        [data-testid="stDialog"] p,
        [data-testid="stDialog"] span,
        [data-testid="stDialog"] div,
        [data-testid="stDialog"] h1,
        [data-testid="stDialog"] h2,
        [data-testid="stDialog"] h3 {{
            color: #172033 !important;
        }}

        [data-testid="stDialog"] [data-testid="stChatMessage"] {{
            background-color: #F1F5F9 !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 12px !important;
            padding: 12px 16px !important;
        }}

        [data-testid="stDialog"] button[kind="secondary"],
        [data-testid="stDialog"] [aria-label="Close"] {{
            background-color: #F1F5F9 !important;
            color: #172033 !important;
            border: 1px solid #CBD5E1 !important;
        }}

        [data-testid="stDialog"] button[kind="secondary"] svg,
        [data-testid="stDialog"] [aria-label="Close"] svg {{
            fill: #172033 !important;
            color: #172033 !important;
        }}

        [data-testid="stDialog"] button[kind="primary"] *,
        [data-testid="stDialog"] [data-testid="stFormSubmitButton"] button[kind="primary"] * {{
            color: #FFFFFF !important;
        }}


        /* =================================================
           GLOBAL
        ================================================= */

        :root {{
            color-scheme: {"dark" if dark else "light"};

            --background-color: {colors["background"]};
            --secondary-background-color: {colors["secondary"]};
            --text-color: {colors["text"]};
            --primary-color: {colors["primary"]};
            --border-color: {colors["border"]};
        }}

        html,
        body,
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"] {{
            background-color: {colors["background"]} !important;
            color: {colors["text"]} !important;
        }}

        [data-testid="stHeader"],
        [data-testid="stToolbar"] {{
            background: transparent !important;
        }}

        /* =================================================
           GLOBAL TEXT
        ================================================= */

        h1, h2, h3, h4, h5, h6 {{
            color: {colors["text"]} !important;
        }}

        [data-testid="stMarkdownContainer"],
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stMarkdownContainer"] strong,
        [data-testid="stMarkdownContainer"] span,
        [data-testid="stText"],
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        label {{
            color: {colors["text"]} !important;
        }}

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {{
            color: {colors["muted"]} !important;
        }}

        /* =================================================
           SIDEBAR
        ================================================= */

        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div:first-child {{
            background-color: {colors["sidebar"]} !important;
            border-color: {colors["border"]} !important;
        }}

        [data-testid="stSidebar"] * {{
            color: {colors["text"]};
        }}

        [data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] {{
            background-color: transparent !important;
            color: {colors["text"]} !important;
            border-radius: 8px !important;
        }}

        [data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]:hover {{
            background-color: {colors["button_hover"]} !important;
            color: {colors["primary"]} !important;
        }}

        /* =================================================
           BUTTONS
        ================================================= */

        .stButton > button,
        .stDownloadButton > button,
        [data-testid="stFormSubmitButton"] button,
        [data-testid="stPopover"] button {{
            background-color: {colors["button"]} !important;
            color: {colors["button_text"]} !important;
            border: 1px solid {colors["border"]} !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            box-shadow: none !important;
            transition: all 0.15s ease;
        }}

        .stButton > button *,
        .stDownloadButton > button *,
        [data-testid="stFormSubmitButton"] button *,
        [data-testid="stPopover"] button * {{
            color: inherit !important;
        }}

        .stButton > button:hover,
        .stDownloadButton > button:hover,
        [data-testid="stFormSubmitButton"] button:hover,
        [data-testid="stPopover"] button:hover {{
            background-color: {colors["button_hover"]} !important;
            color: {colors["primary"]} !important;
            border-color: {colors["primary"]} !important;
        }}

        .stButton > button:focus,
        .stDownloadButton > button:focus,
        [data-testid="stFormSubmitButton"] button:focus {{
            border-color: {colors["primary"]} !important;
            box-shadow: 0 0 0 2px {colors["primary"]}30 !important;
        }}

        .stButton > button:disabled,
        .stDownloadButton > button:disabled {{
            background-color: {colors["secondary"]} !important;
            color: {colors["muted"]} !important;
            border-color: {colors["border"]} !important;
            opacity: 0.55;
        }}

        /* PRIMARY BUTTONS */

        .stButton > button[kind="primary"],
        [data-testid="stFormSubmitButton"] button[kind="primary"] {{
            background-color: {colors["primary"]} !important;
            color: #FFFFFF !important;
            border-color: {colors["primary"]} !important;
        }}

        .stButton > button[kind="primary"] *,
        [data-testid="stFormSubmitButton"] button[kind="primary"] * {{
            color: #FFFFFF !important;
        }}

        .stButton > button[kind="primary"]:hover,
        [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {{
            background-color: {colors["primary_hover"]} !important;
            color: #FFFFFF !important;
            border-color: {colors["primary_hover"]} !important;
        }}

        /* =================================================
           METRICS
        ================================================= */

        [data-testid="stMetric"] {{
            background-color: {colors["card"]} !important;
            border: 1px solid {colors["border"]} !important;
            border-radius: 12px !important;
            padding: 16px !important;
        }}

        [data-testid="stMetricLabel"] {{
            color: {colors["muted"]} !important;
        }}

        [data-testid="stMetricValue"] {{
            color: {colors["text"]} !important;
        }}

        [data-testid="stMetricDelta"] {{
            color: {colors["muted"]} !important;
        }}

        /* =================================================
           CONTAINERS AND BORDERED BOXES
        ================================================= */

        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stHorizontalBlockBorderWrapper"] {{
            background-color: {colors["card"]} !important;
            border: 1px solid {colors["border"]} !important;
            border-radius: 12px !important;
            color: {colors["text"]} !important;
        }}

        /* =================================================
           ALERTS
        ================================================= */

        [data-testid="stAlert"] {{
            background-color: {colors["card"]} !important;
            border: 1px solid {colors["border"]} !important;
            border-radius: 10px !important;
            color: {colors["text"]} !important;
        }}

        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span,
        [data-testid="stAlert"] div {{
            color: {colors["text"]} !important;
        }}

        /* =================================================
           STATUS WIDGETS
        ================================================= */

        [data-testid="stStatus"],
        [data-testid="stStatusWidget"] {{
            background-color: {colors["card"]} !important;
            border: 1px solid {colors["border"]} !important;
            border-radius: 10px !important;
            color: {colors["text"]} !important;
        }}

        [data-testid="stStatus"] *,
        [data-testid="stStatusWidget"] * {{
            color: {colors["text"]} !important;
        }}

        /* =================================================
           EXPANDERS
        ================================================= */

        [data-testid="stExpander"],
        [data-testid="stExpander"] details,
        [data-testid="stExpander"] details > div {{
            background-color: {colors["card"]} !important;
            border-color: {colors["border"]} !important;
            color: {colors["text"]} !important;
        }}

        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary span {{
            color: {colors["text"]} !important;
        }}

        /* =================================================
           INPUTS
        ================================================= */

        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input,
        [data-testid="stTextArea"] textarea,
        [data-testid="stDateInput"] input,
        [data-testid="stTimeInput"] input {{
            background-color: {colors["input"]} !important;
            color: {colors["text"]} !important;
            border: 1px solid {colors["border"]} !important;
            border-radius: 8px !important;
        }}

        [data-testid="stTextInput"] input::placeholder,
        [data-testid="stTextArea"] textarea::placeholder {{
            color: {colors["muted"]} !important;
        }}

        /* =================================================
           SELECTBOX AND MULTISELECT
        ================================================= */

        [data-testid="stSelectbox"] div[data-baseweb="select"],
        [data-testid="stMultiSelect"] div[data-baseweb="select"] {{
            background-color: {colors["input"]} !important;
            color: {colors["text"]} !important;
            border-color: {colors["border"]} !important;
        }}

        [data-testid="stSelectbox"] div[data-baseweb="select"] *,
        [data-testid="stMultiSelect"] div[data-baseweb="select"] * {{
            color: {colors["text"]} !important;
        }}

        [data-baseweb="popover"],
        [data-baseweb="menu"],
        [role="listbox"] {{
            background-color: {colors["card"]} !important;
            border-color: {colors["border"]} !important;
        }}

        [role="option"] {{
            background-color: {colors["card"]} !important;
            color: {colors["text"]} !important;
        }}

        [role="option"]:hover {{
            background-color: {colors["button_hover"]} !important;
        }}

        /* =================================================
           RADIO AND CHECKBOX
        ================================================= */

        [data-testid="stRadio"] *,
        [data-testid="stCheckbox"] * {{
            color: {colors["text"]} !important;
        }}

        /* =================================================
           FILE UPLOADER
        ================================================= */

        [data-testid="stFileUploader"],
        [data-testid="stFileUploader"] section,
        [data-testid="stFileUploader"] section > div,
        [data-testid="stFileUploaderDropzone"] {{
            background-color: {colors["card"]} !important;
            border-color: {colors["border"]} !important;
            color: {colors["text"]} !important;
        }}

        [data-testid="stFileUploader"] section span,
        [data-testid="stFileUploader"] section small,
        [data-testid="stFileUploader"] section p {{
            color: {colors["text"]} !important;
        }}

        /* BROWSE FILES BUTTON */

        [data-testid="stFileUploader"] button,
        [data-testid="stFileUploaderDropzone"] button,
        [data-testid="stFileUploader"] [data-testid="stBaseButton-secondary"] {{
            background-color: {colors["button"]} !important;
            color: {colors["button_text"]} !important;
            border: 1px solid {colors["border"]} !important;
            border-radius: 8px !important;
        }}

        [data-testid="stFileUploader"] button *,
        [data-testid="stFileUploaderDropzone"] button * {{
            color: {colors["button_text"]} !important;
        }}

        [data-testid="stFileUploader"] button:hover,
        [data-testid="stFileUploaderDropzone"] button:hover {{
            background-color: {colors["button_hover"]} !important;
            color: {colors["primary"]} !important;
            border-color: {colors["primary"]} !important;
        }}

        [data-testid="stFileUploader"] button:hover * {{
            color: {colors["primary"]} !important;
        }}

        [data-testid="stFileUploader"] section svg {{
            color: {colors["muted"]} !important;
        }}

        [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] {{
            background-color: {colors["secondary"]} !important;
            border: 1px solid {colors["border"]} !important;
            color: {colors["text"]} !important;
        }}

        /* =================================================
           CHAT AND AI ASSISTANT
        ================================================= */

        [data-testid="stChatMessage"] {{
            background-color: {colors["card"]} !important;
            border: 1px solid {colors["border"]} !important;
            border-radius: 12px !important;
        }}

        [data-testid="stChatMessage"] * {{
            color: {colors["text"]};
        }}

        [data-testid="stChatInput"],
        [data-testid="stChatInput"] > div {{
            background-color: {colors["card"]} !important;
            border-color: {colors["border"]} !important;
        }}

        [data-testid="stChatInput"] textarea {{
            background-color: {colors["input"]} !important;
            color: {colors["text"]} !important;
        }}

        /* =================================================
           HOME PAGE - STATUS AND PROVIDER TEXT
        ================================================= */

        .status-card {{
            background-color: {colors["card"]} !important;
            border: 1px solid {colors["border"]} !important;
            border-radius: 10px !important;
            color: {colors["text"]} !important;
        }}

        .status-card strong {{
            color: {colors["text"]} !important;
        }}

        .status-card p {{
            color: {colors["muted"]} !important;
        }}

        .status-card span {{
            color: {colors["success"]} !important;
        }}

        /* =================================================
           ASSIGNMENT GENERATOR - EMPTY STATE
        ================================================= */

        .empty-state,
        .assignment-empty-state,
        .assignment-placeholder {{
            background-color: {colors["card"]} !important;
            border: 1px solid {colors["border"]} !important;
            color: {colors["text"]} !important;
            border-radius: 12px !important;
        }}

        .empty-state h3,
        .assignment-empty-state h3,
        .assignment-placeholder h3 {{
            color: {colors["text"]} !important;
        }}

        .empty-state p,
        .assignment-empty-state p,
        .assignment-placeholder p {{
            color: {colors["muted"]} !important;
        }}

        /* =================================================
           FIXED BOTTOM AREA AND FOOTER
        ================================================= */

        [data-testid="stBottom"],
        [data-testid="stBottom"] > div,
        [data-testid="stBottom"] > div > div {{
            background-color: {colors["background"]} !important;
            border-color: {colors["border"]} !important;
        }}

        [data-testid="stBottom"] p,
        [data-testid="stBottom"] span,
        [data-testid="stBottom"] label {{
            color: {colors["text"]} !important;
        }}

        [data-testid="stBottom"] textarea,
        [data-testid="stBottom"] input {{
            background-color: {colors["input"]} !important;
            color: {colors["text"]} !important;
            border-color: {colors["border"]} !important;
        }}

        /* =================================================
           DATAFRAMES AND TABLES
        ================================================= */

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {{
            background-color: {colors["card"]} !important;
            color: {colors["text"]} !important;
        }}

        /* =================================================
           CUSTOM DASHBOARD COMPONENTS
        ================================================= */

        .dashboard-card,
        .status-card,
        .empty-state {{
            background-color: {colors["card"]} !important;
            border-color: {colors["border"]} !important;
            color: {colors["text"]} !important;
        }}

        .dashboard-card h3,
        .status-card strong,
        .empty-state h3 {{
            color: {colors["text"]} !important;
        }}

        .dashboard-card p,
        .status-card p,
        .empty-state p {{
            color: {colors["muted"]} !important;
        }}

        .sidebar-footer {{
            border-color: {colors["border"]} !important;
            color: {colors["muted"]} !important;
        }}

        /* =================================================
           DIVIDERS
        ================================================= */

        hr {{
            border-color: {colors["border"]} !important;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# SIDEBAR
# =========================================================

def render_sidebar(pages=None, current_page=None):

    colors = get_theme_colors()

    with st.sidebar:

        st.title("Smart Teacher")
        st.caption("Academic Management System")

        st.divider()

        st.markdown(
            f"""
            <div style="
                color: {colors["muted"]};
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1px;
                margin-bottom: 10px;
            ">
                MAIN MENU
            </div>
            """,
            unsafe_allow_html=True,
        )

        if pages:

            current_title = (
                getattr(current_page, "title", "")
                if current_page is not None
                else ""
            )

            for page in pages:

                page_title = getattr(page, "title", "Page")

                if page_title == current_title:

                    st.markdown(
                        f"""
                        <div style="
                            background: {colors["primary"]}20;
                            border-left: 3px solid {colors["primary"]};
                            border-radius: 7px;
                            padding: 10px 12px;
                            margin: 4px 0 8px 0;
                            color: {colors["primary"]};
                            font-weight: 650;
                        ">
                            {html.escape(page_title)}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                else:

                    st.page_link(
                        page,
                        label=page_title,
                        use_container_width=True,
                    )

        st.divider()

        # APPEARANCE

        st.markdown("**Appearance**")

        current_theme = st.session_state.get(
            "dashboard_theme",
            "Light",
        )

        if current_page is None or getattr(
            current_page, "title", ""
        ) == "Home":

            selected_theme = st.radio(
                "Choose theme",
                ["Light", "Dark"],
                index=0 if current_theme == "Light" else 1,
                horizontal=True,
                key="dashboard_theme_selector",
            )

            if selected_theme != current_theme:
                st.session_state["dashboard_theme"] = selected_theme
                st.rerun()

        else:

            st.caption(f"Current theme: {current_theme}")

        # FOOTER

        st.markdown(
            f"""
            <div class="sidebar-footer">
                <strong>Smart Teacher Assistant</strong><br>
                Academic Management System<br>
                <span style="color:{colors["success"]};">
                    System Active
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# STATUS CARD
# =========================================================

def render_status_card(title, description, status="Active"):

    colors = get_theme_colors()

    safe_title = html.escape(str(title))
    safe_description = html.escape(str(description))
    safe_status = html.escape(str(status))

    st.markdown(
        f"""
        <div class="status-card">
            <div style="
                display:flex;
                justify-content:space-between;
                align-items:center;
                gap:10px;
            ">
                <strong>{safe_title}</strong>

                <span style="
                    color:{colors["success"]};
                    font-size:12px;
                    font-weight:600;
                ">
                    {safe_status}
                </span>
            </div>

            <p style="
                color:{colors["muted"]};
                font-size:13px;
                margin:8px 0 0 0;
            ">
                {safe_description}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# EMPTY STATE
# =========================================================

def render_empty_state(
    title="No data available",
    description="Information will appear here when available.",
):

    safe_title = html.escape(str(title))
    safe_description = html.escape(str(description))

    st.markdown(
        f"""
        <div class="empty-state">
            <h3>{safe_title}</h3>
            <p>{safe_description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# SETUP HELPERS
# =========================================================

def setup_ui(pages=None, current_page=None):

    apply_theme()
    render_sidebar(pages, current_page)


def setup_page_ui(is_home=False):

    apply_theme()

    if is_home:
        render_sidebar()


def setup_ui_theme():

    apply_theme()
