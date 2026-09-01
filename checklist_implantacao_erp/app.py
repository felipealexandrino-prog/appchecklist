from __future__ import annotations

import hashlib
from datetime import datetime

import streamlit as st

from components import (
    apply_styles,
    hero,
    render_checklist_grid,
    render_confirmation,
    render_header_fields,
    render_history,
    render_observations,
    render_page_intro,
    render_pending_section,
    stage_progress,
)
from config.checklist_schema import APP_NAME, STAGES
from models import new_state
from modules import (
    ChecklistPdfError,
    append_history_entry,
    generate_pdf,
    parse_pdf,
    state_digest,
    validate_daily_phrases,
    validate_pdf_upload,
)

st.set_page_config(
    page_title=APP_NAME,
    page_icon="✅",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_styles()


def init_session() -> None:
    if "checklist_state" not in st.session_state:
        st.session_state.checklist_state = new_state()
    st.session_state.setdefault("widget_revision", 0)
    st.session_state.setdefault("finalization_revision", 0)
    st.session_state.setdefault("last_pdf_bytes", None)
    st.session_state.setdefault("last_pdf_digest", None)
    st.session_state.setdefault("imported_file_hash", None)


def reset_widgets() -> None:
    st.session_state.widget_revision += 1
    st.session_state.finalization_revision += 1


def invalidate_export_if_changed() -> None:
    """Só mantém download quando o PDF corresponde ao estado atualmente exibido."""
    if st.session_state.last_pdf_bytes is None:
        return
    current = state_digest(st.session_state.checklist_state)
    if current != st.session_state.last_pdf_digest:
        st.session_state.last_pdf_bytes = None
        st.session_state.last_pdf_digest = None


def checklist_progress(state: dict) -> tuple[int, int]:
    resolved = 0
    total = 0
    stage_states = state.get("stages", [])
    for idx, stage_schema in enumerate(STAGES):
        if idx >= len(stage_states):
            continue
        stage_resolved, stage_total = stage_progress(stage_schema, stage_states[idx], idx)
        resolved += stage_resolved
        total += stage_total
    return resolved, total


init_session()
state = st.session_state.checklist_state

with st.sidebar:
    st.markdown("### Documento")
    uploaded = st.file_uploader(
        "Importar PDF já iniciado",
        type=["pdf"],
        help="Use um PDF exportado anteriormente por este app. O estado editável e o histórico ficam dentro do próprio PDF.",
    )
    if uploaded is not None:
        data = uploaded.getvalue()
        file_hash = hashlib.sha256(data).hexdigest()
        if st.button("Carregar estado do PDF", use_container_width=True):
            errors = validate_pdf_upload(data)
            if errors:
                for error in errors:
                    st.error(error)
            else:
                try:
                    imported_state, warnings = parse_pdf(data)
                    st.session_state.checklist_state = imported_state
                    st.session_state.imported_file_hash = file_hash
                    st.session_state.last_pdf_bytes = None
                    st.session_state.last_pdf_digest = None
                    reset_widgets()
                    for warning in warnings:
                        st.warning(warning)
                    st.success("Checklist importado. O histórico anterior permanece bloqueado para edição.")
                    st.rerun()
                except ChecklistPdfError as exc:
                    st.error(str(exc))

    st.divider()
    if st.button("Novo checklist", use_container_width=True):
        st.session_state.checklist_state = new_state()
        st.session_state.last_pdf_bytes = None
        st.session_state.last_pdf_digest = None
        st.session_state.imported_file_hash = None
        reset_widgets()
        st.rerun()

    st.divider()
    checked, total = checklist_progress(state)
    progress = checked / total if total else 0
    st.metric("Itens resolvidos", f"{checked}/{total}")
    st.progress(progress)
    st.caption("Sem banco de dados: o PDF exportado é o arquivo de continuidade do trabalho.")

hero()

page1, page2, pending_tab = st.tabs(["Página 1 · Checklist", "Página 2 · Observações e histórico", "Pendências"])

with page1:
    render_page_intro(
        "Página 1 — Cabeçalho operacional, conteúdo integral das 9 etapas em grid de cards e confirmação geral da implantação."
    )
    render_header_fields(state)
    st.divider()
    render_checklist_grid(state)
    st.divider()
    render_confirmation(state)

with page2:
    render_page_intro(
        "Página 2 — 9 caixas de observações por etapa e seção imutável de Atualizações Diárias / Histórico."
    )
    render_observations(state)
    st.divider()
    render_history(state)

    # Uma alteração posterior invalida o PDF anterior, evitando baixar um arquivo
    # que não represente exatamente o checklist atualmente visível.
    invalidate_export_if_changed()

    st.divider()
    st.subheader("Finalizar edição diária")
    st.markdown(
        """
        <div class="obj-finalization-note">
            Para liberar o PDF atualizado, preencha a <strong>Atualização do dia</strong>.
            O campo <strong>Próximos tópicos a serem discutidos</strong> é opcional. Ambos serão inseridos em menor escala
            na seção <strong>Atualizações Diárias / Histórico</strong> e,
            nas próximas importações, permanecerão somente para leitura.
        </div>
        """,
        unsafe_allow_html=True,
    )

    fr = st.session_state.finalization_revision
    phrase_1 = st.text_area(
        "Atualização do dia *",
        key=f"final:{fr}:phrase_1",
        placeholder="Descreva a atualização realizada no dia.",
        height=86,
    )
    phrase_2 = st.text_area(
        "Próximos tópicos a serem discutidos",
        key=f"final:{fr}:phrase_2",
        placeholder="Opcional: registre os próximos assuntos, validações ou decisões a tratar.",
        height=86,
    )

    phrase_errors = validate_daily_phrases(phrase_1, phrase_2)
    can_finalize = not phrase_errors

    action_col, download_col = st.columns([1, 1])
    with action_col:
        finalize_clicked = st.button(
            "Finalizar o dia e gerar PDF",
            type="primary",
            use_container_width=True,
            disabled=not can_finalize,
            help=None if can_finalize else "Preencha a atualização do dia para liberar a finalização.",
        )
        if not can_finalize:
            st.caption("O PDF só pode ser gerado depois que a atualização obrigatória do dia for preenchida.")

        if finalize_clicked:
            errors = validate_daily_phrases(phrase_1, phrase_2)
            if errors:
                for error in errors:
                    st.error(error)
            else:
                finalized_state = append_history_entry(state, phrase_1, phrase_2)
                pdf_bytes = generate_pdf(finalized_state)
                st.session_state.checklist_state = finalized_state
                st.session_state.last_pdf_bytes = pdf_bytes
                st.session_state.last_pdf_digest = state_digest(finalized_state)
                st.session_state.finalization_revision += 1
                st.success("Dia finalizado. A atualização foi registrada no histórico e o PDF foi liberado.")
                st.rerun()

    with download_col:
        if st.session_state.last_pdf_bytes:
            client = st.session_state.checklist_state.get("header", {}).get("empresa_cliente", "").strip()
            safe_client = "".join(ch for ch in client if ch.isalnum() or ch in "-_ ").strip().replace(" ", "_")
            date_part = datetime.now().strftime("%Y-%m-%d")
            filename = f"checklist_implantacao_{safe_client or 'cliente'}_{date_part}.pdf"
            st.download_button(
                "Baixar PDF atualizado",
                data=st.session_state.last_pdf_bytes,
                file_name=filename,
                mime="application/pdf",
                use_container_width=True,
            )
            st.caption("O download corresponde ao estado finalizado acima.")
        else:
            st.info("O download é liberado após preencher a atualização obrigatória do dia e finalizar.")


with pending_tab:
    render_page_intro("Lista dinâmica consolidada das pendências ativas da implantação.")
    render_pending_section(st.session_state.checklist_state)
