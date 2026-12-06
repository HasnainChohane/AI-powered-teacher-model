
import streamlit as st
import html


# =========================================================
# THEME COLORS
# =========================================================

def apply_theme():

    colors = get_theme_colors()

    st.markdown(
        f"""
        <style>

        /* Paste your existing CSS here */

        </style>
        """,
        unsafe_allow_html=True,
    )
