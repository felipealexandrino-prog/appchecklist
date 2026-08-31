from __future__ import annotations

from datetime import datetime
from html import escape
from typing import Any

import streamlit as st

from config.checklist_schema import (
    CONFIRMATION_FIELDS,
    CONFIRMATION_TITLE,
    HEADER_FIELDS,
    HEADER_TITLE,
    STAGE_FOOTER_FIELDS,
    STAGE_FOOTER_LABEL,
    STAGES,
)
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
    st.subheader(HEADER_TITLE)
    render_page_intro("Clique em qualquer campo e digite diretamente. Nenhum formulário intermediário é necessário.")
    header = state.setdefault("header", {})

    # Seis campos compactos em duas linhas de três colunas, como cabeçalho operacional.
    compact_fields = HEADER_FIELDS[:6]
    for start in range(0, len(compact_fields), 3):
        cols = st.columns(3)
        for offset, field_schema in enumerate(compact_fields[start : start + 3]):
            field_id = field_schema["id"]
            with cols[offset]:
                value = st.text_input(
                    field_schema["label"],
                    value=str(header.get(field_id, "")),
                    placeholder=field_schema.get("placeholder", ""),
                    key=_key(f"header.{field_id}"),
                )
                _update_if_changed(header, field_id, value, state)

    obs_schema = HEADER_FIELDS[6]
    obs_id = obs_schema["id"]
    value = st.text_area(
        obs_schema["label"],
        value=str(header.get(obs_id, "")),
        height=78,
        key=_key(f"header.{obs_id}"),
    )
    _update_if_changed(header, obs_id, value, state)


def _render_check(stage_state: dict[str, Any], row: dict[str, Any], stage_index: int, state: dict[str, Any]) -> None:
    checks = stage_state.setdefault("checks", {})
    check_id = row["id"]
    current = bool(checks.get(check_id, False))
    checked = st.checkbox(
        row["label"],
        value=current,
        key=_key(f"stage.{stage_index}.check.{check_id}"),
    )
    if checked != current:
        checks[check_id] = checked
        touch(state)


def _render_inline_checks(
    stage_state: dict[str, Any], row: dict[str, Any], stage_index: int, state: dict[str, Any]
) -> None:
    items = row.get("items", [])
    checks = stage_state.setdefault("checks", {})
    cols = st.columns(max(1, len(items)), gap="small")
    for idx, item in enumerate(items):
        check_id = item["id"]
        current = bool(checks.get(check_id, False))
        with cols[idx]:
            checked = st.checkbox(
                item["label"],
                value=current,
                key=_key(f"stage.{stage_index}.check.{check_id}"),
            )
        if checked != current:
            checks[check_id] = checked
            touch(state)


def _render_field(stage_state: dict[str, Any], row: dict[str, Any], stage_index: int, state: dict[str, Any]) -> None:
    fields = stage_state.setdefault("fields", {})
    field_id = row["id"]
    value = st.text_input(
        row["label"],
        value=str(fields.get(field_id, "")),
        key=_key(f"stage.{stage_index}.field.{field_id}"),
    )
    _update_if_changed(fields, field_id, value, state)


def _render_stage_row(stage_state: dict[str, Any], row: dict[str, Any], stage_index: int, state: dict[str, Any]) -> None:
    row_type = row.get("type")
    if row_type == "check":
        _render_check(stage_state, row, stage_index, state)
    elif row_type == "inline_checks":
        _render_inline_checks(stage_state, row, stage_index, state)
    elif row_type == "field":
        _render_field(stage_state, row, stage_index, state)
    elif row_type == "note":
        st.markdown(f'<div class="obj-stage-note">{escape(row.get("text", ""))}</div>', unsafe_allow_html=True)


def _render_stage_card(stage_schema: dict[str, Any], stage_state: dict[str, Any], stage_index: int, state: dict[str, Any]) -> None:
    with st.container(border=True):
        st.markdown(f'<div class="obj-stage-title">{escape(stage_schema["title"])}</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="obj-stage-objective"><strong>Objetivo:</strong> {escape(stage_schema["objective"])}</div>',
            unsafe_allow_html=True,
        )

        for row in stage_schema.get("prelude", []):
            _render_stage_row(stage_state, row, stage_index, state)

        for section in stage_schema.get("sections", []):
            title = section.get("title", "")
            if title:
                st.markdown(f'<div class="obj-stage-group">{escape(title)}</div>', unsafe_allow_html=True)
            for row in section.get("rows", []):
                _render_stage_row(stage_state, row, stage_index, state)

        st.markdown(f'<div class="obj-stage-footer-label">{escape(STAGE_FOOTER_LABEL)}</div>', unsafe_allow_html=True)
        footer = stage_state.setdefault("footer", {})
        footer_cols = st.columns(3, gap="small")
        for idx, footer_schema in enumerate(STAGE_FOOTER_FIELDS):
            field_id = footer_schema["id"]
            with footer_cols[idx]:
                value = st.text_input(
                    footer_schema["label"],
                    value=str(footer.get(field_id, "")),
                    placeholder=footer_schema.get("placeholder", ""),
                    key=_key(f"stage.{stage_index}.footer.{field_id}"),
                )
                _update_if_changed(footer, field_id, value, state)


def render_checklist_grid(state: dict[str, Any]) -> None:
    st.subheader("9 ETAPAS DA IMPLANTAÇÃO")
    render_page_intro("Todos os checkups respondem com um único clique. O conteúdo abaixo é integral e não é resumido.")
    stage_states = state.get("stages", [])

    for row_start in range(0, 9, 3):
        cols = st.columns(3, gap="medium")
        for offset in range(3):
            idx = row_start + offset
            if idx >= len(STAGES) or idx >= len(stage_states):
                continue
            with cols[offset]:
                _render_stage_card(STAGES[idx], stage_states[idx], idx, state)


def render_confirmation(state: dict[str, Any]) -> None:
    st.subheader(CONFIRMATION_TITLE)
    conf = state.setdefault("confirmation", {})

    row1 = st.columns([1.2, 1.0])
    for col_idx, schema_idx in enumerate([0, 1]):
        schema = CONFIRMATION_FIELDS[schema_idx]
        with row1[col_idx]:
            value = st.text_input(
                schema["label"],
                value=str(conf.get(schema["id"], "")),
                key=_key(f"confirmation.{schema['id']}"),
            )
            _update_if_changed(conf, schema["id"], value, state)

    row2 = st.columns([1.2, 1.0, 0.9])
    for col_idx, schema_idx in enumerate([2, 3, 4]):
        schema = CONFIRMATION_FIELDS[schema_idx]
        with row2[col_idx]:
            value = st.text_input(
                schema["label"],
                value=str(conf.get(schema["id"], "")),
                placeholder=schema.get("placeholder", ""),
                key=_key(f"confirmation.{schema['id']}"),
            )
            _update_if_changed(conf, schema["id"], value, state)


def render_observations(state: dict[str, Any]) -> None:
    st.subheader("OBSERVAÇÕES POR ETAPA")
    render_page_intro("São 9 áreas independentes para registros manuais e anotações longas do analista.")
    stage_states = state.get("stages", [])

    for row_start in range(0, 9, 3):
        cols = st.columns(3, gap="medium")
        for offset in range(3):
            idx = row_start + offset
            if idx >= len(STAGES) or idx >= len(stage_states):
                continue
            stage_state = stage_states[idx]
            with cols[offset]:
                with st.container(border=True):
                    st.markdown(f'<div class="obj-stage-title compact">{escape(STAGES[idx]["title"])}</div>', unsafe_allow_html=True)
                    obs = st.text_area(
                        f"Observações da {STAGES[idx]['title']}",
                        value=str(stage_state.get("observations", "")),
                        height=170,
                        label_visibility="collapsed",
                        placeholder="Digite as observações desta etapa...",
                        key=_key(f"stage.{idx}.observations"),
                    )
                    if obs != stage_state.get("observations", ""):
                        stage_state["observations"] = obs
                        touch(state)


def render_history(state: dict[str, Any]) -> None:
    st.subheader("Atualizações Diárias / Histórico")
    history = state.get("history", [])
    if not history:
        st.caption("Nenhuma finalização diária registrada até o momento.")
        return

    st.caption("🔒 Registros anteriores são somente leitura. Checkups e demais textos continuam editáveis.")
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
