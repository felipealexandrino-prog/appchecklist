from __future__ import annotations

import streamlit as st

from config.checklist_schema import BRAND


def apply_styles() -> None:
    """Tema adaptativo sem conflito entre Light/Dark/System do Streamlit.

    O CSS não usa f-string de propósito: blocos CSS usam chaves e, em uma
    f-string, uma chave esquecida pode ser interpretada como expressão Python
    e derrubar o app (ex.: ``color: var(--text-color)`` gerando NameError).
    """
    css = """
    <style>
    :root { color-scheme: light dark; }

    /* O Streamlit continua sendo a fonte da verdade para Light/Dark/System. */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: var(--background-color) !important;
        color: var(--text-color) !important;
    }

    [data-testid="stHeader"] { background: transparent; }

    .block-container {
        max-width: 1480px;
        padding-top: 1.1rem;
        padding-bottom: 3rem;
    }

    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stCaptionContainer"],
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {
        color: var(--text-color) !important;
    }

    /* Inputs permanecem nativos, legíveis e editáveis com um clique. */
    .stTextInput input,
    .stTextArea textarea,
    [data-baseweb="input"] input,
    [data-baseweb="textarea"] textarea {
        background: var(--secondary-background-color) !important;
        color: var(--text-color) !important;
        -webkit-text-fill-color: var(--text-color) !important;
        caret-color: var(--primary-color) !important;
        border-color: color-mix(in srgb, var(--text-color) 22%, transparent) !important;
    }

    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {
        color: var(--text-color) !important;
        -webkit-text-fill-color: var(--text-color) !important;
        opacity: .48 !important;
    }

    .stSelectbox [data-baseweb="select"] > div,
    .stRadio [role="radiogroup"] {
        color: var(--text-color) !important;
    }

    .stSelectbox [data-baseweb="select"] > div {
        background: var(--secondary-background-color) !important;
    }

    /* Cards do checklist. */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--secondary-background-color) !important;
        color: var(--text-color) !important;
        border-color: color-mix(in srgb, var(--text-color) 18%, transparent) !important;
        border-radius: 14px;
        transition: border-color .18s ease, box-shadow .18s ease, transform .18s ease;
    }

    /* Quando 100% dos itens do card estiverem Ok ou Disp., a própria presença
       do marcador interno ativa o destaque do wrapper do Streamlit. */
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.obj-stage-complete-marker) {
        border-color: #16A34A !important;
        box-shadow: 0 0 0 1px rgba(22, 163, 74, .24), 0 8px 22px rgba(22, 163, 74, .16) !important;
    }

    .stCheckbox label,
    .stCheckbox label p {
        color: var(--text-color) !important;
        cursor: pointer;
    }

    .stCheckbox [data-testid="stMarkdownContainer"] p {
        font-size: .84rem;
        line-height: 1.22;
    }

    .stTabs [data-baseweb="tab-list"] { gap: .35rem; }
    .stTabs [data-baseweb="tab"] { color: var(--text-color) !important; }
    .stTabs [aria-selected="true"] { color: var(--primary-color) !important; }

    .obj-hero {
        background: __NAVY__;
        color: #FFFFFF;
        border-radius: 16px;
        padding: 18px 22px;
        margin-bottom: 14px;
        box-shadow: 0 1px 2px rgba(0, 0, 0, .12);
    }
    .obj-hero strong { color: #FFFFFF !important; font-size: 1.25rem; }
    .obj-hero small { color: #FFFFFF !important; opacity: .82; }
    .obj-accent {
        width: 92px;
        height: 4px;
        border-radius: 99px;
        background: __ORANGE__;
        margin-top: 9px;
    }

    .obj-page-intro {
        color: var(--text-color) !important;
        opacity: .70;
        font-size: .88rem;
        margin: -.2rem 0 .85rem 0;
    }

    .obj-check-label {
        color: var(--text-color) !important;
        font-size: .80rem;
        line-height: 1.22;
        padding-top: .18rem;
    }

    .obj-status-badge {
        display: block;
        width: 100%;
        min-width: 42px;
        text-align: center;
        padding: .18rem .25rem;
        border-radius: 7px;
        font-size: .70rem;
        font-weight: 800;
        border: 1px solid color-mix(in srgb, var(--text-color) 18%, transparent);
        box-sizing: border-box;
    }
    .obj-status-badge.empty {
        background: var(--secondary-background-color);
        color: var(--text-color);
        opacity: .55;
    }
    .obj-status-badge.waiting {
        background: #F4C542;
        color: #3C2C00 !important;
        border-color: #D5A900;
    }
    .obj-status-badge.ok {
        background: #17834A;
        color: #FFFFFF !important;
        border-color: #126B3C;
    }
    .obj-status-badge.dispensed {
        background: #2457B8;
        color: #FFFFFF !important;
        border-color: #1C4595;
    }

    [data-testid="stPopover"] button {
        min-height: 2rem;
        padding-left: .4rem;
        padding-right: .4rem;
    }

    .obj-stage-heading {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: .55rem;
        margin: 0 0 .36rem 0;
    }

    .obj-stage-title {
        color: var(--text-color) !important;
        font-size: .96rem;
        line-height: 1.22;
        font-weight: 800;
        margin: 0;
        min-width: 0;
    }
    .obj-stage-title.compact { font-size: .88rem; margin-bottom: .45rem; }

    .obj-stage-progress {
        flex: 0 0 auto;
        min-width: 52px;
        text-align: center;
        font-size: .72rem;
        line-height: 1;
        font-weight: 900;
        padding: .38rem .48rem;
        border-radius: 999px;
        color: var(--text-color) !important;
        background: var(--background-color);
        border: 1px solid color-mix(in srgb, var(--text-color) 18%, transparent);
    }

    .obj-stage-progress.complete {
        color: #FFFFFF !important;
        background: #16A34A;
        border-color: #15803D;
        box-shadow: 0 2px 8px rgba(22, 163, 74, .24);
    }

    .obj-stage-complete-marker {
        display: none;
    }

    .obj-stage-objective {
        color: var(--text-color) !important;
        font-size: .78rem;
        line-height: 1.30;
        opacity: .86;
        padding: .46rem .55rem;
        margin-bottom: .48rem;
        border-left: 3px solid var(--primary-color);
        background: color-mix(in srgb, var(--secondary-background-color) 88%, var(--primary-color) 12%);
        border-radius: 0 8px 8px 0;
    }

    .obj-stage-group {
        color: var(--text-color) !important;
        font-size: .74rem;
        line-height: 1.2;
        font-weight: 800;
        letter-spacing: .02em;
        margin: .62rem 0 .20rem 0;
    }

    .obj-stage-note {
        color: var(--text-color) !important;
        font-size: .73rem;
        line-height: 1.32;
        opacity: .82;
        padding: .42rem .52rem;
        margin-top: .4rem;
        border: 1px solid color-mix(in srgb, var(--text-color) 16%, transparent);
        border-radius: 8px;
    }

    .obj-stage-footer-label {
        color: var(--text-color) !important;
        font-size: .70rem;
        font-weight: 800;
        margin-top: .72rem;
        padding-top: .45rem;
        border-top: 1px solid color-mix(in srgb, var(--text-color) 16%, transparent);
    }

    .obj-history {
        color: var(--text-color) !important;
        border: 1px solid color-mix(in srgb, var(--text-color) 18%, transparent);
        background: var(--secondary-background-color) !important;
        border-radius: 12px;
        padding: 11px 13px;
        margin-bottom: 8px;
    }
    .obj-history strong { color: var(--text-color) !important; }
    .obj-history-date {
        color: var(--text-color) !important;
        opacity: .68;
        font-size: .78rem;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .obj-lock {
        color: var(--text-color) !important;
        opacity: .55;
        font-size: .75rem;
        margin-top: 5px;
    }

    .obj-finalization-note {
        color: var(--text-color) !important;
        border-left: 3px solid var(--primary-color);
        background: var(--secondary-background-color) !important;
        border-radius: 0 10px 10px 0;
        padding: 10px 12px;
        margin: .2rem 0 1rem 0;
    }

    div.stButton > button,
    div[data-testid="stDownloadButton"] > button { border-radius: 10px; }
    div[data-testid="stDownloadButton"] > button { width: 100%; }

    button:focus-visible,
    input:focus-visible,
    textarea:focus-visible,
    [role="checkbox"]:focus-visible,
    [role="tab"]:focus-visible {
        outline: 2px solid var(--primary-color) !important;
        outline-offset: 2px;
    }

    @media (max-width: 900px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .obj-hero { padding: 16px 18px; }
        .obj-stage-progress { min-width: 48px; font-size: .68rem; }
    }
    </style>
    """
    css = css.replace("__NAVY__", BRAND["navy"]).replace("__ORANGE__", BRAND["orange"])
    st.markdown(css, unsafe_allow_html=True)
