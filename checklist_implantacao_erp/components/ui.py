from __future__ import annotations

from datetime import datetime
from html import escape
from typing import Any

import streamlit as st

from config.checklist_schema import HEADER_FIELDS
from models.checklist_state import touch


def _key(path: str) -> str:
    revision = st.session_state.get("widget_revision", 0)
    return f"r{revision}:{path}"


def _update_if_changed(container: dict[str, Any], field: str, value: Any, state: dict[str, Any]) -> None:
    if container.get(field) != value:
        container[field] = value
        touch(state)


def hero() -> None:
    st.markdown(
        """
        <div class="obj-hero">
          <strong>Checklist Inteligente de Implantação ERP</strong><br>
          <small>Objetivo Sistemas • edição direta, continuidade por PDF e histórico diário</small>
          <div class="obj-accent"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_page_intro(text: str) -> None:
    st.markdown(f'<div class="obj-page-intro">{escape(text)}</div>', unsafe_allow_html=True)


def render_header_fields(state: dict[str, Any]) -> None:
    st.subheader("Cabeçalho operacional")
    render_page_intro("Clique em qualquer campo e digite diretamente. As alterações ficam no estado atual do checklist.")
    cols = st.columns(2)
    header = state.setdefault("header", {})
    for idx, (field, label) in enumerate(HEADER_FIELDS):
        with cols[idx % 2]:
            value = st.text_input(
                label,
                value=str(header.get(field, "")),
                key=_key(f"header.{field}"),
            )
            _update_if_changed(header, field, value, state)


def render_checklist_grid(state: dict[str, Any]) -> None:
    st.subheader("9 etapas da implantação")
    render_page_intro("Cada checkup é alterado diretamente com um único clique, sem formulário de confirmação.")
    stages = state.get("stages", [])
    for row_start in range(0, min(len(stages), 9), 3):
        cols = st.columns(3)
        for offset, stage in enumerate(stages[row_start : row_start + 3]):
            stage_index = row_start + offset
            with cols[offset]:
                with st.container(border=True):
                    st.markdown(f"**{stage.get('title', f'Etapa {stage_index + 1}')}**")
                    for item_index, item in enumerate(stage.get("items", [])):
                        checked = st.checkbox(
                            item.get("label", f"Item {item_index + 1}"),
                            value=bool(item.get("checked", False)),
                            key=_key(f"stage.{stage_index}.item.{item_index}"),
                        )
                        if checked != bool(item.get("checked", False)):
                            item["checked"] = checked
                            touch(state)


def render_confirmation(state: dict[str, Any]) -> None:
    st.subheader("Rodapé de confirmação")
    conf = state.setdefault("confirmation", {})
    statuses = ["Em andamento", "Com pendências", "Pronto para Go-Live", "Concluído"]
    current_status = conf.get("status_dia", "Em andamento")
    current_index = statuses.index(current_status) if current_status in statuses else 0

    cols = st.columns([1.1, 1.3, 1.3, 0.7])
    with cols[0]:
        status = st.selectbox(
            "Status do dia",
            statuses,
            index=current_index,
            key=_key("confirmation.status"),
        )
        _update_if_changed(conf, "status_dia", status, state)
    with cols[1]:
        value = st.text_input(
            "Responsável implantação",
            value=conf.get("responsavel_implantacao", ""),
            key=_key("confirmation.implantacao"),
        )
        _update_if_changed(conf, "responsavel_implantacao", value, state)
    with cols[2]:
        value = st.text_input(
            "Responsável cliente",
            value=conf.get("responsavel_cliente", ""),
            key=_key("confirmation.cliente"),
        )
        _update_if_changed(conf, "responsavel_cliente", value, state)
    with cols[3]:
        value = st.checkbox(
            "Confirmado",
            value=bool(conf.get("confirmado", False)),
            key=_key("confirmation.confirmado"),
        )
        _update_if_changed(conf, "confirmado", value, state)


def render_observations(state: dict[str, Any]) -> None:
    st.subheader("Observações por etapa")
    render_page_intro("Clique na área de observação e escreva livremente. O conteúdo continua editável após reimportar o PDF.")
    stages = state.get("stages", [])
    for row_start in range(0, min(len(stages), 9), 3):
        cols = st.columns(3)
        for offset, stage in enumerate(stages[row_start : row_start + 3]):
            idx = row_start + offset
            with cols[offset]:
                with st.container(border=True):
                    st.markdown(f"**{stage.get('title', f'Etapa {idx + 1}')}**")
                    obs = st.text_area(
                        "Observações",
                        value=stage.get("observations", ""),
                        height=135,
                        label_visibility="collapsed",
                        placeholder="Digite a observação desta etapa...",
                        key=_key(f"stage.{idx}.observations"),
                    )
                    if obs != stage.get("observations", ""):
                        stage["observations"] = obs
                        touch(state)


def render_history(state: dict[str, Any]) -> None:
    st.subheader("Atualizações Diárias / Histórico")
    history = state.get("history", [])
    if not history:
        st.caption("Nenhuma finalização diária registrada até o momento.")
        return

    st.caption("🔒 Registros de dias anteriores são somente leitura. Checkups, cabeçalho e observações continuam editáveis.")
    for entry in reversed(history):
        timestamp = str(entry.get("timestamp", ""))
        try:
            display_date = datetime.fromisoformat(timestamp).strftime("%d/%m/%Y %H:%M")
        except Exception:
            display_date = timestamp

        finalized_by = escape(str(entry.get("finalized_by", "")).strip())
        actor = f" • {finalized_by}" if finalized_by else ""
        phrase_1 = escape(str(entry.get("phrase_1", "")))
        phrase_2 = escape(str(entry.get("phrase_2", "")))
        display_date = escape(display_date)

        st.markdown(
            f"""
            <div class="obj-history">
                <div class="obj-history-date">🔒 {display_date}{actor}</div>
                <div><strong>1.</strong> {phrase_1}</div>
                <div><strong>2.</strong> {phrase_2}</div>
                <div class="obj-lock">Histórico bloqueado para edição.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
