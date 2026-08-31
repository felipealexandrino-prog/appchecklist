from __future__ import annotations

from datetime import datetime
from typing import Any

import streamlit as st

from config.checklist_schema import HEADER_FIELDS
from models.checklist_state import touch


def _key(path: str) -> str:
    revision = st.session_state.get("widget_revision", 0)
    return f"r{revision}:{path}"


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


def render_header_fields(state: dict[str, Any]) -> None:
    st.subheader("Cabeçalho operacional")
    cols = st.columns(2)
    for idx, (field, label) in enumerate(HEADER_FIELDS):
        with cols[idx % 2]:
            value = st.text_input(
                label,
                value=str(state["header"].get(field, "")),
                key=_key(f"header.{field}"),
            )
            if value != state["header"].get(field, ""):
                state["header"][field] = value
                touch(state)


def render_checklist_grid(state: dict[str, Any]) -> None:
    st.subheader("9 etapas da implantação")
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
                        if checked != item.get("checked", False):
                            item["checked"] = checked
                            touch(state)


def render_confirmation(state: dict[str, Any]) -> None:
    st.subheader("Confirmação operacional")
    conf = state.setdefault("confirmation", {})
    cols = st.columns([1.1, 1.3, 1.3, 0.7])
    with cols[0]:
        status = st.selectbox(
            "Status do dia",
            ["Em andamento", "Com pendências", "Pronto para Go-Live", "Concluído"],
            index=["Em andamento", "Com pendências", "Pronto para Go-Live", "Concluído"].index(conf.get("status_dia", "Em andamento"))
            if conf.get("status_dia", "Em andamento") in ["Em andamento", "Com pendências", "Pronto para Go-Live", "Concluído"]
            else 0,
            key=_key("confirmation.status"),
        )
        conf["status_dia"] = status
    with cols[1]:
        conf["responsavel_implantacao"] = st.text_input(
            "Responsável implantação",
            value=conf.get("responsavel_implantacao", ""),
            key=_key("confirmation.implantacao"),
        )
    with cols[2]:
        conf["responsavel_cliente"] = st.text_input(
            "Responsável cliente",
            value=conf.get("responsavel_cliente", ""),
            key=_key("confirmation.cliente"),
        )
    with cols[3]:
        conf["confirmado"] = st.checkbox(
            "Confirmado",
            value=bool(conf.get("confirmado", False)),
            key=_key("confirmation.confirmado"),
        )
    touch(state)


def render_observations(state: dict[str, Any]) -> None:
    st.subheader("Observações por etapa")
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
    for entry in reversed(history):
        timestamp = str(entry.get("timestamp", ""))
        try:
            display_date = datetime.fromisoformat(timestamp).strftime("%d/%m/%Y %H:%M")
        except Exception:
            display_date = timestamp
        finalized_by = entry.get("finalized_by", "")
        actor = f" • {finalized_by}" if finalized_by else ""
        st.markdown(
            f"""
            <div class="obj-history">
                <div class="obj-history-date">🔒 {display_date}{actor}</div>
                <div><strong>1.</strong> {entry.get('phrase_1', '')}</div>
                <div><strong>2.</strong> {entry.get('phrase_2', '')}</div>
                <div class="obj-lock">Histórico carregado é somente leitura.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
