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
)
from config.checklist_schema import APP_NAME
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
    """A generated PDF is downloadable only while it matches current edits."""
    if st.session_state.last_pdf_bytes is None:
        return
    current = state_digest(st.session_state.checklist_state)
    if current != st.session_state.last_pdf_digest:
        st.session_state.last_pdf_bytes = None
        st.session_state.last_pdf_digest = None


init_session()
state = st.session_state.checklist_state

with st.sidebar:
    st.markdown("### Documento")
    uploaded = st.file_uploader(
        "Importar PDF já iniciado",
        type=["pdf"],
        help="Use um PDF exportado anteriormente por este app.",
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
                    st.success("Checklist importado. O histórico anterior permanece bloqueado.")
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
    checked = sum(
        1
        for stage in state.get("stages", [])
        for item in stage.get("items", [])
        if item.get("checked")
    )
    total = sum(len(stage.get("items", [])) for stage in state.get("stages", []))
    progress = checked / total if total else 0
    st.metric("Checkups concluídos", f"{checked}/{total}")
    st.progress(progress)
    st.caption("Sem banco de dados: o PDF exportado é o arquivo de continuidade do trabalho.")

hero()

page1, page2 = st.tabs(["Página 1 · Checklist", "Página 2 · Observações e histórico"])

with page1:
    render_page_intro("Página 1 — Cabeçalho operacional, 9 etapas da implantação e rodapé de confirmação.")
    render_header_fields(state)
    st.divider()
    render_checklist_grid(state)
    st.divider()
    render_confirmation(state)

with page2:
    render_page_intro("Página 2 — Observações editáveis por etapa e histórico diário imutável.")
    render_observations(state)
    st.divider()
    render_history(state)

    # Any edit made after a PDF was generated invalidates that download. The
    # user must finalize again so the exported document always matches the UI.
    invalidate_export_if_changed()

    st.divider()
    st.subheader("Finalizar edição diária")
    st.markdown(
        """
        <div class="obj-finalization-note">
            Para gerar o PDF atualizado, informe obrigatoriamente as duas frases do dia.
            Elas serão gravadas em tamanho reduzido na seção <strong>Atualizações Diárias / Histórico</strong>
            e ficarão bloqueadas nas próximas importações.
        </div>
        """,
        unsafe_allow_html=True,
    )

    fr = st.session_state.finalization_revision
    phrase_1 = st.text_area(
        "Frase 1 — O que foi concluído/atualizado hoje? *",
        key=f"final:{fr}:phrase_1",
        placeholder="Ex.: Cadastro de produtos revisado e saldos iniciais conferidos.",
        height=86,
    )
    phrase_2 = st.text_area(
        "Frase 2 — O que fica pendente ou qual é o próximo passo? *",
        key=f"final:{fr}:phrase_2",
        placeholder="Ex.: Amanhã será realizado o teste completo de NFC-e e treinamento do caixa.",
        height=86,
    )
    finalized_by = st.text_input(
        "Responsável pela atualização (opcional)",
        key=f"final:{fr}:by",
        placeholder="Nome do responsável",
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
            help=None if can_finalize else "Preencha as duas frases obrigatórias para liberar a finalização.",
        )
        if not can_finalize:
            st.caption("Preencha as duas frases obrigatórias para liberar a geração do PDF.")

        if finalize_clicked:
            # Defensive validation remains here even though the button is disabled
            # while invalid, protecting the business rule if the UI changes later.
            errors = validate_daily_phrases(phrase_1, phrase_2)
            if errors:
                for error in errors:
                    st.error(error)
            else:
                finalized_state = append_history_entry(state, phrase_1, phrase_2, finalized_by)
                pdf_bytes = generate_pdf(finalized_state)
                st.session_state.checklist_state = finalized_state
                st.session_state.last_pdf_bytes = pdf_bytes
                st.session_state.last_pdf_digest = state_digest(finalized_state)
                st.session_state.finalization_revision += 1
                st.success("Dia finalizado. As duas frases foram registradas no histórico e o PDF está pronto.")
                st.rerun()

    with download_col:
        if st.session_state.last_pdf_bytes:
            client = st.session_state.checklist_state.get("header", {}).get("cliente", "").strip()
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
            st.caption("O download corresponde exatamente ao estado finalizado acima.")
        else:
            st.info("O download será liberado somente após finalizar o dia com as 2 frases obrigatórias.")
