from __future__ import annotations

import streamlit as st

from config.checklist_schema import BRAND


def apply_styles() -> None:
    st.markdown(
        f"""
        <style>
        .stApp {{ background: #F6F7FB; }}
        [data-testid="stHeader"] {{ background: transparent; }}
        .block-container {{ max-width: 1380px; padding-top: 1.25rem; padding-bottom: 3rem; }}
        h1, h2, h3 {{ color: {BRAND['navy']}; }}
        .obj-hero {{
            background: {BRAND['navy']}; color: white; border-radius: 16px;
            padding: 18px 22px; margin-bottom: 14px;
        }}
        .obj-hero strong {{ font-size: 1.25rem; }}
        .obj-hero small {{ opacity: .78; }}
        .obj-accent {{ width: 92px; height: 4px; border-radius: 99px; background: {BRAND['orange']}; margin-top: 9px; }}
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: white; border-radius: 14px;
        }}
        .obj-muted {{ color: {BRAND['muted']}; font-size: .86rem; }}
        .obj-history {{
            border: 1px solid {BRAND['border']}; background: #FFFFFF;
            border-radius: 12px; padding: 10px 12px; margin-bottom: 8px;
        }}
        .obj-history-date {{ color: {BRAND['muted']}; font-size: .78rem; font-weight: 700; }}
        .obj-lock {{ color: {BRAND['muted']}; font-size: .75rem; }}
        div.stButton > button[kind="primary"] {{ border-radius: 10px; }}
        div[data-testid="stDownloadButton"] > button {{ width: 100%; border-radius: 10px; }}
        </style>
        """,
        unsafe_allow_html=True,
    )
