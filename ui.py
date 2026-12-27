from html import escape
from pathlib import Path
import streamlit as st


def apply_global_styles():
    css_path = Path(__file__).parent / "styles.css"

    if css_path.exists():
        with open(css_path, "r", encoding="utf-8-sig") as file:
            css = file.read()

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )


def render_page_header(title, subtitle=None):
    safe_title = escape(str(title))

    subtitle_html = ""

    if subtitle:
        subtitle_html = f"""
        <p style="
            margin: 8px 0 0 0;
            color: #64748b;
            font-size: 15px;
        ">
            {escape(str(subtitle))}
        </p>
        """

    st.markdown(
        f"""
        <div style="
            margin-bottom: 28px;
            padding-bottom: 20px;
            border-bottom: 1px solid #e2e8f0;
        ">
            <h1 style="
                margin: 0;
                color: #172033;
                font-size: 32px;
                font-weight: 750;
                letter-spacing: -1px;
            ">
                {safe_title}
            </h1>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_sidebar_brand():
    st.sidebar.markdown(
        """
        <div style="padding: 12px 4px 24px 4px;">
            <div style="
                color: #ffffff;
                font-size: 24px;
                font-weight: 750;
                letter-spacing: -0.8px;
            ">
                ILMO
            </div>
            <div style="
                color: #cbd5e1;
                font-size: 13px;
                margin-top: 6px;
            ">
                Intelligent Lead Management &amp; Outreach
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_section_header(title, description=None):
    st.subheader(title)

    if description:
        st.caption(description)


def render_sidebar_footer():
    st.sidebar.divider()
    st.sidebar.caption("Intelligent Lead Management & Outreach")
    st.sidebar.caption("AI-powered sales workspace")
