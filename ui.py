
import streamlit as st


# =========================================================
# THEME COLORS
# =========================================================

def get_theme_colors():
    dark = st.session_state.get("dashboard_theme", "Light") == "Dark"

    if dark:
        colors = {
            "bg": "#0B1120",
            "sidebar": "#111827",
            "card": "#172033",
            "card_alt": "#1E293B",
            "text": "#F8FAFC",
            "muted": "#B6C2D2",
            "border": "#334155",
            "primary": "#6366F1",
            "success": "#10B981",
            "warning": "#F59E0B",
            "input": "#1E293B",
        }
    else:
        colors = {
            "bg": "#F5F7FB",
            "sidebar": "#FFFFFF",
            "card": "#FFFFFF",
            "card_alt": "#F8FAFC",
            "text": "#172033",
            "muted": "#64748B",
            "border": "#E2E8F0",
            "primary": "#4F46E5",
            "success": "#059669",
            "warning": "#D97706",
            "input": "#FFFFFF",
        }

    # Compatibility aliases for existing application pages
    colors.update({
        "background": colors["bg"],
        "page": colors["bg"],
        "bg_color": colors["bg"],
        "card_bg": colors["card"],
        "text_color": colors["text"],
        "muted_color": colors["muted"],
        "border_color": colors["border"],
        "primary_color": colors["primary"],
        "input_bg": colors["input"],
        "sidebar_bg": colors["sidebar"],
    })

    return colors


# =========================================================
# APPLY GLOBAL THEME
# =========================================================

def apply_theme():
    c = get_theme_colors()

    st.markdown(
        f"""
        <style>

        :root {{
            --app-bg: {c["bg"]};
            --card-bg: {c["card"]};
            --text-color: {c["text"]};
            --muted-color: {c["muted"]};
            --border-color: {c["border"]};
            --input-bg: {c["input"]};
            --primary-color: {c["primary"]};
        }}

        /* Main application */

        .stApp {{
            background: {c["bg"]} !important;
            color: {c["text"]} !important;
        }}

        [data-testid="stAppViewContainer"] {{
            background: {c["bg"]} !important;
        }}

        [data-testid="stMain"] {{
            background: {c["bg"]} !important;
        }}

        [data-testid="stMainBlockContainer"] {{
            background: transparent !important;
        }}

        [data-testid="stHeader"] {{
            background: {c["bg"]} !important;
        }}

        /* Main text */

        h1, h2, h3, h4, h5, h6,
        p, li, label,
        [data-testid="stMarkdownContainer"] {{
            color: {c["text"]};
        }}

        [data-testid="stCaptionContainer"],
        .stCaption {{
            color: {c["muted"]} !important;
        }}

        /* Sidebar */

        [data-testid="stSidebar"] {{
            background: {c["sidebar"]} !important;
            border-right: 1px solid {c["border"]} !important;
        }}

        [data-testid="stSidebar"] > div:first-child {{
            background: {c["sidebar"]} !important;
        }}

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] a {{
            color: {c["text"]} !important;
        }}

        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
            color: {c["muted"]} !important;
        }}

        /* Text inputs */

        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input,
        .stDateInput input,
        .stTimeInput input {{
            background-color: {c["input"]} !important;
            color: {c["text"]} !important;
            -webkit-text-fill-color: {c["text"]} !important;
            caret-color: {c["primary"]} !important;
            border: 1px solid {c["border"]} !important;
            border-radius: 9px !important;
            opacity: 1 !important;
        }}

        .stTextInput input::placeholder,
        .stTextArea textarea::placeholder,
        .stNumberInput input::placeholder {{
            color: {c["muted"]} !important;
            -webkit-text-fill-color: {c["muted"]} !important;
            opacity: 1 !important;
        }}

        /* Chat input */

        [data-testid="stChatInput"] {{
            background: {c["card"]} !important;
            border: 1px solid {c["border"]} !important;
            border-radius: 14px !important;
        }}

        [data-testid="stChatInput"] textarea,
        [data-testid="stChatInput"] textarea:focus {{
            background: {c["input"]} !important;
            color: {c["text"]} !important;
            -webkit-text-fill-color: {c["text"]} !important;
            caret-color: {c["primary"]} !important;
            opacity: 1 !important;
        }}

        [data-testid="stChatInput"] textarea::placeholder {{
            color: {c["muted"]} !important;
            -webkit-text-fill-color: {c["muted"]} !important;
            opacity: 1 !important;
        }}

        /* BaseWeb inputs */

        [data-baseweb="input"] > div,
        [data-baseweb="textarea"],
        [data-baseweb="select"] > div {{
            background: {c["input"]} !important;
            border-color: {c["border"]} !important;
        }}

        [data-baseweb="input"] input,
        [data-baseweb="textarea"] textarea {{
            color: {c["text"]} !important;
            -webkit-text-fill-color: {c["text"]} !important;
            caret-color: {c["primary"]} !important;
        }}

        /* Select dropdown */

        [data-baseweb="select"] *,
        [data-baseweb="popover"] *,
        [role="listbox"] *,
        [role="option"] {{
            color: {c["text"]} !important;
        }}

        [data-baseweb="popover"],
        [role="listbox"] {{
            background: {c["card"]} !important;
            border: 1px solid {c["border"]} !important;
        }}

        /* File uploader */

        [data-testid="stFileUploader"] {{
            background: {c["card"]} !important;
            border: 1px dashed {c["border"]} !important;
            border-radius: 12px !important;
            padding: 12px !important;
        }}

        [data-testid="stFileUploader"] section {{
            background: {c["card"]} !important;
        }}

        [data-testid="stFileUploader"] button {{
            color: {c["text"]} !important;
            border: 1px solid {c["border"]} !important;
        }}

        /* Buttons */

        .stButton button,
        .stDownloadButton button,
        .stFormSubmitButton button {{
            border-radius: 9px !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
        }}

        .stButton button:hover {{
            border-color: {c["primary"]} !important;
            color: {c["primary"]} !important;
        }}

        /* Metrics */

        [data-testid="stMetric"] {{
            background: {c["card"]} !important;
            padding: 15px !important;
            border: 1px solid {c["border"]} !important;
            border-radius: 12px !important;
        }}

        [data-testid="stMetricValue"],
        [data-testid="stMetricLabel"] {{
            color: {c["text"]} !important;
        }}

        [data-testid="stMetricDelta"] {{
            color: {c["success"]} !important;
        }}

        /* Cards and containers */

        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-color: {c["border"]} !important;
        }}

        [data-testid="stForm"] {{
            background: {c["card"]} !important;
            border: 1px solid {c["border"]} !important;
            border-radius: 12px !important;
            padding: 16px !important;
        }}

        /* Radio and checkbox */

        [data-testid="stRadio"],
        [data-testid="stCheckbox"] {{
            color: {c["text"]} !important;
        }}

        /* Alerts */

        [data-testid="stAlert"] {{
            border-radius: 10px !important;
        }}

        /* Tables */

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {{
            color: {c["text"]} !important;
        }}

        /* Sidebar branding */

        .sidebar-brand {{
            padding: 18px 12px;
            margin-bottom: 14px;
            background: {c["card_alt"]};
            border: 1px solid {c["border"]};
            border-radius: 14px;
        }}

        .sidebar-brand h2 {{
            margin: 0;
            font-size: 20px;
            font-weight: 750;
            color: {c["text"]} !important;
        }}

        .sidebar-brand p {{
            margin: 5px 0 0 0;
            color: {c["muted"]} !important;
            font-size: 12px;
        }}

        .sidebar-section {{
            color: {c["muted"]} !important;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1px;
            margin: 20px 0 8px 8px;
            text-transform: uppercase;
        }}

        /* Dashboard header */

        .dashboard-header {{
            padding: 25px;
            margin-bottom: 20px;
            border-radius: 16px;
            background: linear-gradient(
                115deg,
                {c["primary"]},
                #3730A3
            );
            color: white !important;
        }}

        .dashboard-header h1,
        .dashboard-header h2,
        .dashboard-header p {{
            color: white !important;
        }}

        /* Module cards */

        .module-card {{
            background: {c["card"]};
            border: 1px solid {c["border"]};
            border-radius: 13px;
            padding: 17px;
            min-height: 125px;
            margin-bottom: 10px;
        }}

        .module-card h4 {{
            color: {c["text"]} !important;
            margin: 0 0 8px 0;
        }}

        .module-card p {{
            color: {c["muted"]} !important;
            font-size: 13px;
            line-height: 1.5;
        }}

        /* Announcements */

        .announcement-card {{
            background: {c["card"]};
            border: 1px solid {c["border"]};
            border-left: 4px solid {c["primary"]};
            border-radius: 10px;
            padding: 14px;
            margin-bottom: 10px;
        }}

        /* Dividers */

        hr {{
            border-color: {c["border"]} !important;
        }}

        /* Expander */

        [data-testid="stExpander"] {{
            border: 1px solid {c["border"]} !important;
            border-radius: 10px !important;
        }}

        /* General input text visibility */

        input,
        textarea {{
            color: {c["text"]} !important;
            -webkit-text-fill-color: {c["text"]} !important;
        }}

        /* Mobile layout */

        @media (max-width: 768px) {{
            .dashboard-header {{
                padding: 18px;
            }}

            .module-card {{
                min-height: auto;
            }}
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# SIDEBAR
# =========================================================

def render_sidebar(pages=None, current_page=None):
    c = get_theme_colors()

    with st.sidebar:

        st.markdown(
            """
            <div class="sidebar-brand">
                <h2>Smart Teacher</h2>
                <p>Academic Management Workspace</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="sidebar-section">Appearance</div>',
            unsafe_allow_html=True,
        )

        current_theme = st.session_state.get(
            "dashboard_theme",
            "Light"
        )

        theme = st.radio(
            "Choose theme",
            ["Light", "Dark"],
            index=0 if current_theme == "Light" else 1,
            horizontal=True,
            key="dashboard_theme_selector",
            label_visibility="collapsed",
        )

        if theme != st.session_state.get("dashboard_theme"):
            st.session_state.dashboard_theme = theme
            st.rerun()

        st.divider()

        st.markdown(
            '<div class="sidebar-section">Main Navigation</div>',
            unsafe_allow_html=True,
        )

        if pages:
            for page in pages:
                st.page_link(
                    page,
                    label=page.title,
                    icon=page.icon,
                    use_container_width=True,
                )

        st.divider()

        st.caption("Smart Teacher Assistant")
        st.caption("Teaching • Learning • Management")


# =========================================================
# EMPTY STATE
# =========================================================

def render_empty_state(message):
    c = get_theme_colors()

    st.markdown(
        f"""
        <div style="
            background:{c['card']};
            color:{c['muted']};
            border:1px dashed {c['border']};
            border-radius:12px;
            padding:28px 16px;
            text-align:center;
            font-size:14px;
        ">
            {message}
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# STATUS CARD
# =========================================================

def render_status_card(title, value, description=""):
    c = get_theme_colors()

    st.markdown(
        f"""
        <div style="
            background:{c['card']};
            border:1px solid {c['border']};
            border-radius:12px;
            padding:16px;
        ">
            <div style="
                color:{c['muted']};
                font-size:13px;
            ">
                {title}
            </div>

            <div style="
                color:{c['text']};
                font-size:25px;
                font-weight:750;
                margin:7px 0;
            ">
                {value}
            </div>

            <div style="
                color:{c['muted']};
                font-size:12px;
            ">
                {description}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# COMPATIBILITY FUNCTIONS
# =========================================================

def setup_ui():
    apply_theme()


def setup_page_ui():
    apply_theme()


def setup_ui_theme():
    apply_theme()
