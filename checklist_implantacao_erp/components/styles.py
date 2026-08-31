from __future__ import annotations

import streamlit as st

from config.checklist_schema import BRAND


def apply_styles() -> None:
    """Apply theme-safe visual refinements.

    Streamlit owns the active Light/Dark/System palette. Custom components use
    Streamlit CSS variables instead of fixed page/card/text colors so a theme
    change never leaves light surfaces with light text (or the inverse).
    """
    st.markdown(
        f"""
        <style>
        /* -------------------------------------------------------------
           Theme foundation: never hard-code the application's page colors.
           These variables are updated by Streamlit when Light/Dark changes.
           ------------------------------------------------------------- */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {{
            background: var(--background-color);
            color: var(--text-color);
        }}

        [data-testid="stHeader"] {{
            background: transparent;
        }}

        .block-container {{
            max-width: 1380px;
            padding-top: 1.25rem;
            padding-bottom: 3rem;
        }}

        /* Native headings/widgets must always follow the active theme. */
        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp h4,
        .stApp h5,
        .stApp h6,
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        [data-testid="stMarkdownContainer"],
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stCaptionContainer"],
        [data-testid="stMetricLabel"],
        [data-testid="stMetricValue"] {{
            color: var(--text-color);
        }}

        /* Inputs remain native/direct-editing, only their palette is made
           explicit so custom CSS cannot break Streamlit's theme contrast. */
        .stTextInput input,
        .stTextArea textarea {{
            background: var(--secondary-background-color) !important;
            color: var(--text-color) !important;
            caret-color: var(--primary-color) !important;
        }}

        .stTextInput input::placeholder,
        .stTextArea textarea::placeholder {{
            color: var(--text-color) !important;
            opacity: .48;
        }}

        .stSelectbox [data-baseweb="select"] > div {{
            background: var(--secondary-background-color);
            color: var(--text-color);
        }}

        /* Bordered Streamlit containers are the visual cards used by stages. */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: var(--secondary-background-color);
            border-color: rgba(128, 128, 128, .25);
            border-radius: 14px;
        }}

        /* Checkbox text and clickable target stay fully native. */
        .stCheckbox label,
        .stCheckbox label p {{
            color: var(--text-color) !important;
            cursor: pointer;
        }}

        /* Tabs represent the two original pages. */
        .stTabs [data-baseweb="tab-list"] {{
            gap: .35rem;
        }}

        .stTabs [data-baseweb="tab"] {{
            color: var(--text-color);
        }}

        .stTabs [aria-selected="true"] {{
            color: var(--primary-color) !important;
        }}

        /* Brand header intentionally keeps institutional colors in both modes. */
        .obj-hero {{
            background: {BRAND['navy']};
            color: #FFFFFF;
            border-radius: 16px;
            padding: 18px 22px;
            margin-bottom: 14px;
            box-shadow: 0 1px 2px rgba(0, 0, 0, .12);
        }}

        .obj-hero strong {{
            color: #FFFFFF;
            font-size: 1.25rem;
        }}

        .obj-hero small {{
            color: #FFFFFF;
            opacity: .80;
        }}

        .obj-accent {{
            width: 92px;
            height: 4px;
            border-radius: 99px;
            background: {BRAND['orange']};
            margin-top: 9px;
        }}

        .obj-page-intro {{
            color: var(--text-color);
            opacity: .72;
            font-size: .88rem;
            margin: -.2rem 0 .85rem 0;
        }}

        .obj-muted {{
            color: var(--text-color);
            opacity: .66;
            font-size: .86rem;
        }}

        .obj-history {{
            color: var(--text-color);
            border: 1px solid rgba(128, 128, 128, .25);
            background: var(--secondary-background-color);
            border-radius: 12px;
            padding: 11px 13px;
            margin-bottom: 8px;
        }}

        .obj-history strong {{
            color: var(--text-color);
        }}

        .obj-history-date {{
            color: var(--text-color);
            opacity: .68;
            font-size: .78rem;
            font-weight: 700;
            margin-bottom: 4px;
        }}

        .obj-lock {{
            color: var(--text-color);
            opacity: .55;
            font-size: .75rem;
            margin-top: 5px;
        }}

        .obj-finalization-note {{
            color: var(--text-color);
            border-left: 3px solid var(--primary-color);
            background: var(--secondary-background-color);
            border-radius: 0 10px 10px 0;
            padding: 10px 12px;
            margin: .2rem 0 1rem 0;
        }}

        div.stButton > button,
        div[data-testid="stDownloadButton"] > button {{
            border-radius: 10px;
        }}

        div[data-testid="stDownloadButton"] > button {{
            width: 100%;
        }}

        /* Keyboard usability / ISO 9241-110 support. */
        button:focus-visible,
        input:focus-visible,
        textarea:focus-visible,
        [role="checkbox"]:focus-visible,
        [role="tab"]:focus-visible {{
            outline: 2px solid var(--primary-color) !important;
            outline-offset: 2px;
        }}

        @media (max-width: 900px) {{
            .block-container {{
                padding-left: 1rem;
                padding-right: 1rem;
            }}
            .obj-hero {{
                padding: 16px 18px;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
