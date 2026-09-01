from __future__ import annotations

from datetime import datetime
from html import escape
from typing import Any

import streamlit as st

from config.checklist_schema import (
    BRAND,
    CONFIRMATION_FIELDS,
    CONFIRMATION_TITLE,
    HEADER_FIELDS,
    HEADER_TITLE,
    STAGE_FOOTER_FIELDS,
    STAGE_FOOTER_LABEL,
    STAGES,
)
from models.checklist_state import CHECK_STATUSES, SERVICE_DECISION_IDS, stage_progress, touch
from modules.checklist_items import iter_stage_items, stage_name

STATUS_META = {
    "vazio": {"label": "—", "short": "", "class": "empty"},
    "aguardando_cliente": {"label": "A.C", "short": "A.C", "class": "waiting"},
    "ok": {"label": "Ok", "short": "Ok", "class": "ok"},
    "dispensado": {"label": "Disp.", "short": "Disp.", "class": "dispensed"},
}


def _key(path: str) -> str:
    revision = st.session_state.get("widget_revision", 0)
    return f"r{revision}:{path}"


def _update_if_changed(container: dict[str, Any], field: str, value: Any, state: dict[str, Any]) -> None:
    if container.get(field) != value:
        container[field] = value
        touch(state)


def _next_status(current: str) -> str:
    try:
        idx = CHECK_STATUSES.index(current)
    except ValueError:
        idx = 0
    return CHECK_STATUSES[(idx + 1) % len(CHECK_STATUSES)]




def hero() -> None:
    st.markdown(
        """
        <div class="obj-hero">
          <strong>Checklist Inteligente de Implantação ERP</strong><br>
          <small>Objetivo Sistemas • edição direta, pendências e continuidade por PDF</small>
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
    compact_fields = HEADER_FIELDS[:6]
    for start in range(0, len(compact_fields), 3):
        cols = st.columns(3)
        for offset, field_schema in enumerate(compact_fields[start : start + 3]):
            field_id = field_schema["id"]
            with cols[offset]:
                value = st.text_input(
                    field_schema["label"], value=str(header.get(field_id, "")),
                    placeholder=field_schema.get("placeholder", ""), key=_key(f"header.{field_id}")
                )
                _update_if_changed(header, field_id, value, state)
    obs_schema = HEADER_FIELDS[6]
    obs_id = obs_schema["id"]
    value = st.text_area(obs_schema["label"], value=str(header.get(obs_id, "")), height=78, key=_key(f"header.{obs_id}"))
    _update_if_changed(header, obs_id, value, state)


def _status_badge(status: str) -> None:
    meta = STATUS_META.get(status, STATUS_META["vazio"])
    label = meta["label"] or "—"
    st.markdown(f'<span class="obj-status-badge {meta["class"]}">{escape(label)}</span>', unsafe_allow_html=True)


def _render_item_controls(stage_state: dict[str, Any], check_id: str, label: str, stage_index: int, state: dict[str, Any]) -> None:
    checks = stage_state.setdefault("checks", {})
    meta_map = stage_state.setdefault("item_meta", {})
    item_meta = meta_map.setdefault(check_id, {"note": "", "responsible": "", "pending_active": False})
    current = str(checks.get(check_id, "vazio"))
    if current not in CHECK_STATUSES:
        current = "ok" if bool(current) else "vazio"
        checks[check_id] = current

    status_col, text_col, obs_col = st.columns([0.72, 5.6, 0.9], gap="small", vertical_alignment="center")
    with status_col:
        _status_badge(current)
        if st.button("↻", key=_key(f"stage.{stage_index}.cycle.{check_id}"), use_container_width=True):
            checks[check_id] = _next_status(current)
            touch(state)
            st.rerun()
    with text_col:
        st.markdown(f'<div class="obj-check-label">{escape(label)}</div>', unsafe_allow_html=True)
    with obs_col:
        pop = st.popover("📝", help="Observação / responsável deste item", use_container_width=True)
        with pop:
            note = st.text_area(
                "Observação / evidência", value=str(item_meta.get("note", "")),
                key=_key(f"stage.{stage_index}.itemmeta.{check_id}.note"), height=90,
                placeholder="Anotação rápida, evidência ou detalhe da pendência..."
            )
            responsible = st.text_input(
                "Responsável", value=str(item_meta.get("responsible", "")),
                key=_key(f"stage.{stage_index}.itemmeta.{check_id}.responsible"),
                placeholder="Cliente, técnico, contador..."
            )
            pending_active = st.toggle(
                "Observação representa pendência ativa", value=bool(item_meta.get("pending_active", False)),
                key=_key(f"stage.{stage_index}.itemmeta.{check_id}.pending")
            )
            changed = False
            if note != item_meta.get("note", ""):
                item_meta["note"] = note; changed = True
            if responsible != item_meta.get("responsible", ""):
                item_meta["responsible"] = responsible; changed = True
            if pending_active != bool(item_meta.get("pending_active", False)):
                item_meta["pending_active"] = pending_active; changed = True
            if changed:
                touch(state)


def _render_check_field_controls(stage_state: dict[str, Any], row: dict[str, Any], stage_index: int, state: dict[str, Any]) -> None:
    check_id = row["id"]
    label = row["label"]
    checks = stage_state.setdefault("checks", {})
    fields = stage_state.setdefault("fields", {})
    meta_map = stage_state.setdefault("item_meta", {})
    item_meta = meta_map.setdefault(check_id, {"note": "", "responsible": "", "pending_active": False})
    current = str(checks.get(check_id, "vazio"))
    if current not in CHECK_STATUSES:
        current = "ok" if bool(current) else "vazio"
        checks[check_id] = current

    status_col, label_col, field_col, obs_col = st.columns([0.72, 1.35, 3.9, 0.9], gap="small", vertical_alignment="center")
    with status_col:
        _status_badge(current)
        if st.button("↻", key=_key(f"stage.{stage_index}.cycle.{check_id}"), use_container_width=True):
            checks[check_id] = _next_status(current)
            touch(state)
            st.rerun()
    with label_col:
        st.markdown(f'<div class="obj-check-label">{escape(label)}</div>', unsafe_allow_html=True)
    with field_col:
        value = st.text_input(
            label,
            value=str(fields.get(check_id, "")),
            label_visibility="collapsed",
            placeholder="Descreva as integrações...",
            key=_key(f"stage.{stage_index}.field.{check_id}"),
        )
        _update_if_changed(fields, check_id, value, state)
    with obs_col:
        pop = st.popover("📝", help="Observação / responsável deste item", use_container_width=True)
        with pop:
            note = st.text_area(
                "Observação / evidência", value=str(item_meta.get("note", "")),
                key=_key(f"stage.{stage_index}.itemmeta.{check_id}.note"), height=90,
                placeholder="Anotação rápida, evidência ou detalhe da pendência..."
            )
            responsible = st.text_input(
                "Responsável", value=str(item_meta.get("responsible", "")),
                key=_key(f"stage.{stage_index}.itemmeta.{check_id}.responsible"),
                placeholder="Cliente, técnico, contador..."
            )
            pending_active = st.toggle(
                "Observação representa pendência ativa", value=bool(item_meta.get("pending_active", False)),
                key=_key(f"stage.{stage_index}.itemmeta.{check_id}.pending")
            )
            changed = False
            if note != item_meta.get("note", ""):
                item_meta["note"] = note; changed = True
            if responsible != item_meta.get("responsible", ""):
                item_meta["responsible"] = responsible; changed = True
            if pending_active != bool(item_meta.get("pending_active", False)):
                item_meta["pending_active"] = pending_active; changed = True
            if changed:
                touch(state)


def _render_inline_checks(stage_state: dict[str, Any], row: dict[str, Any], stage_index: int, state: dict[str, Any]) -> None:
    # Mantém o conteúdo integral, mas cada item usa o mesmo mecanismo de 4 estados.
    for item in row.get("items", []):
        _render_item_controls(stage_state, item["id"], item["label"], stage_index, state)


def _render_field(stage_state: dict[str, Any], row: dict[str, Any], stage_index: int, state: dict[str, Any]) -> None:
    fields = stage_state.setdefault("fields", {})
    field_id = row["id"]
    value = st.text_input(row["label"], value=str(fields.get(field_id, "")), key=_key(f"stage.{stage_index}.field.{field_id}"))
    _update_if_changed(fields, field_id, value, state)


def _apply_service_module_rule(stage_state: dict[str, Any], answer: str, state: dict[str, Any]) -> None:
    if answer != "Não":
        return
    protected = {"modulo_servicos_sim", "modulo_servicos_nao"}
    changed = False
    for check_id in list(stage_state.setdefault("checks", {})):
        if check_id not in protected and stage_state["checks"].get(check_id) != "dispensado":
            stage_state["checks"][check_id] = "dispensado"
            changed = True
    if changed:
        touch(state)


def _render_service_question(stage_state: dict[str, Any], stage_index: int, state: dict[str, Any]) -> None:
    current = str(stage_state.get("service_module", ""))
    options = ["Não informado", "Sim", "Não"]
    index = options.index(current) if current in options else 0
    answer = st.radio(
        "Cliente vai trabalhar com módulo de serviços?",
        options, index=index, horizontal=True,
        key=_key(f"stage.{stage_index}.service_module")
    )
    normalized = "" if answer == "Não informado" else answer
    if normalized != current:
        stage_state["service_module"] = normalized
        if normalized == "Sim":
            stage_state["checks"]["modulo_servicos_sim"] = "ok"
            stage_state["checks"]["modulo_servicos_nao"] = "vazio"
        elif normalized == "Não":
            stage_state["checks"]["modulo_servicos_sim"] = "vazio"
            stage_state["checks"]["modulo_servicos_nao"] = "ok"
        touch(state)
        _apply_service_module_rule(stage_state, normalized, state)
        st.rerun()
    _apply_service_module_rule(stage_state, normalized, state)


def _render_stage_row(stage_state: dict[str, Any], row: dict[str, Any], stage_index: int, state: dict[str, Any]) -> None:
    row_type = row.get("type")
    if row_type == "check":
        _render_item_controls(stage_state, row["id"], row["label"], stage_index, state)
    elif row_type == "check_field":
        _render_check_field_controls(stage_state, row, stage_index, state)
    elif row_type == "inline_checks":
        # A pergunta Sim/Não da etapa 03 tem controle dedicado logo acima.
        ids = {i.get("id") for i in row.get("items", [])}
        if stage_index == 2 and ids == {"modulo_servicos_sim", "modulo_servicos_nao"}:
            return
        _render_inline_checks(stage_state, row, stage_index, state)
    elif row_type == "field":
        _render_field(stage_state, row, stage_index, state)
    elif row_type == "note":
        st.markdown(f'<div class="obj-stage-note">{escape(row.get("text", ""))}</div>', unsafe_allow_html=True)


def _render_stage_card(stage_schema: dict[str, Any], stage_state: dict[str, Any], stage_index: int, state: dict[str, Any]) -> None:
    resolved, total = stage_progress(stage_schema, stage_state, stage_index)
    complete = total > 0 and resolved == total
    progress_class = "complete" if complete else ""
    with st.container(border=True):
        if complete:
            st.markdown('<span class="obj-stage-complete-marker"></span>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="obj-stage-heading">'
            f'<div class="obj-stage-title">{escape(stage_schema["title"])}</div>'
            f'<div class="obj-stage-progress {progress_class}">{resolved}/{total}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="obj-stage-objective"><strong>Objetivo:</strong> {escape(stage_schema["objective"])}</div>', unsafe_allow_html=True)
        if stage_schema["id"] == "etapa_03":
            _render_service_question(stage_state, stage_index, state)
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
                    footer_schema["label"], value=str(footer.get(field_id, "")),
                    placeholder=footer_schema.get("placeholder", ""), key=_key(f"stage.{stage_index}.footer.{field_id}")
                )
                _update_if_changed(footer, field_id, value, state)


def render_checklist_grid(state: dict[str, Any]) -> None:
    st.subheader("9 ETAPAS DA IMPLANTAÇÃO")
    render_page_intro("Clique no botão de status para alternar: vazio → A.C → Ok → Disp. Use 📝 para observação/evidência do item.")
    stage_states = state.get("stages", [])
    for row_start in range(0, 9, 3):
        cols = st.columns(3, gap="medium")
        for offset in range(3):
            idx = row_start + offset
            if idx < len(STAGES) and idx < len(stage_states):
                with cols[offset]:
                    _render_stage_card(STAGES[idx], stage_states[idx], idx, state)


def render_confirmation(state: dict[str, Any]) -> None:
    st.subheader(CONFIRMATION_TITLE)
    conf = state.setdefault("confirmation", {})
    row1 = st.columns([1.2, 1.0])
    for col_idx, schema_idx in enumerate([0, 1]):
        schema = CONFIRMATION_FIELDS[schema_idx]
        with row1[col_idx]:
            value = st.text_input(schema["label"], value=str(conf.get(schema["id"], "")), key=_key(f"confirmation.{schema['id']}"))
            _update_if_changed(conf, schema["id"], value, state)
    row2 = st.columns([1.2, 1.0, 0.9])
    for col_idx, schema_idx in enumerate([2, 3, 4]):
        schema = CONFIRMATION_FIELDS[schema_idx]
        with row2[col_idx]:
            value = st.text_input(schema["label"], value=str(conf.get(schema["id"], "")), placeholder=schema.get("placeholder", ""), key=_key(f"confirmation.{schema['id']}"))
            _update_if_changed(conf, schema["id"], value, state)


def _stage_item_observations(stage_schema: dict[str, Any], stage_state: dict[str, Any], stage_index: int) -> list[dict[str, str]]:
    meta = stage_state.get("item_meta", {})
    result: list[dict[str, str]] = []
    for item in iter_stage_items(stage_schema, stage_index):
        item_meta = meta.get(item["check_id"], {}) if isinstance(meta.get(item["check_id"], {}), dict) else {}
        note = str(item_meta.get("note", "")).strip()
        if not note:
            continue
        result.append({
            "ID": item["display_id"],
            "TÓPICO": item["label"],
            "OBSERVAÇÃO": note,
        })
    return result


def render_observations(state: dict[str, Any]) -> None:
    st.subheader("OBSERVAÇÕES POR ETAPA")
    render_page_intro(
        "As observações vinculadas aos itens aparecem automaticamente no módulo correto. "
        "O campo inferior de cada card continua disponível para registro manual adicional do analista."
    )
    stage_states = state.get("stages", [])
    for row_start in range(0, 9, 3):
        cols = st.columns(3, gap="medium")
        for offset in range(3):
            idx = row_start + offset
            if idx >= len(STAGES) or idx >= len(stage_states):
                continue
            stage_state = stage_states[idx]
            item_notes = _stage_item_observations(STAGES[idx], stage_state, idx)
            with cols[offset]:
                with st.container(border=True):
                    st.markdown(f'<div class="obj-stage-title compact">{escape(STAGES[idx]["title"])}</div>', unsafe_allow_html=True)
                    if item_notes:
                        for item_note in item_notes:
                            safe_note = escape(item_note["OBSERVAÇÃO"]).replace("\n", "<br>")
                            st.markdown(
                                f'<div class="obj-observation-entry">'
                                f'<div class="obj-observation-topic"><strong>{escape(item_note["ID"])} - {escape(item_note["TÓPICO"])}</strong></div>'
                                f'<div class="obj-observation-text">{safe_note}</div>'
                                f'</div>',
                                unsafe_allow_html=True,
                            )
                    else:
                        st.markdown('<div class="obj-observation-empty">Nenhuma observação vinculada a item nesta etapa.</div>', unsafe_allow_html=True)

                    obs = st.text_area(
                        "Registro manual adicional",
                        value=str(stage_state.get("observations", "")),
                        height=110,
                        placeholder="Anotação geral/longa desta etapa...",
                        key=_key(f"stage.{idx}.observations"),
                    )
                    if obs != stage_state.get("observations", ""):
                        stage_state["observations"] = obs
                        touch(state)


def collect_pending_items(state: dict[str, Any]) -> list[dict[str, str]]:
    """Lista apenas pendências reais: A.C ou item explicitamente aberto e ainda não resolvido."""
    result: list[dict[str, str]] = []
    stage_states = state.get("stages", [])
    for idx, stage_schema in enumerate(STAGES):
        if idx >= len(stage_states):
            continue
        stage_state = stage_states[idx]
        checks = stage_state.get("checks", {})
        meta = stage_state.get("item_meta", {})
        for item in iter_stage_items(stage_schema, idx):
            check_id = item["check_id"]
            status = str(checks.get(check_id, "vazio"))
            item_meta = meta.get(check_id, {}) if isinstance(meta.get(check_id, {}), dict) else {}
            note = str(item_meta.get("note", "")).strip()
            pending_active = bool(item_meta.get("pending_active", False))
            resolved = status in {"ok", "dispensado"}
            is_waiting = status == "aguardando_cliente"
            is_open_note = pending_active and bool(note) and not resolved
            if not (is_waiting or is_open_note):
                continue
            result.append({
                "ID": item["display_id"],
                "ETAPA": stage_name(stage_schema),
                "TÓPICO": item["label"],
                "RESPONSÁVEL": str(item_meta.get("responsible", "")).strip() or "-",
                "STATUS": "Aguardando cliente" if is_waiting else "Em aberto",
                "OBSERVAÇÃO / EVIDÊNCIA": note or "-",
            })
    return result


def render_pending_section(state: dict[str, Any]) -> None:
    pending = collect_pending_items(state)
    st.subheader("PENDÊNCIAS DA IMPLANTAÇÃO")
    st.markdown(
        f'<div class="obj-pending-summary">'
        f'<strong>{len(pending)} pendência(s) encontrada(s)</strong>'
        f'<span>Critério: bloqueado, em andamento, aguardando cliente ou item com observação/evidência ainda não concluído.</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
    if not pending:
        st.success("Nenhuma pendência ativa no momento.")
        return

    headers = ["ID", "ETAPA", "TÓPICO", "RESPONSÁVEL", "STATUS", "OBSERVAÇÃO / EVIDÊNCIA"]
    html = ['<div class="obj-pending-table-wrap"><table class="obj-pending-table"><thead><tr>']
    html.extend(f'<th>{escape(h)}</th>' for h in headers)
    html.append('</tr></thead><tbody>')
    for row in pending:
        status_class = "waiting" if row["STATUS"] == "Aguardando cliente" else "open"
        html.append('<tr>')
        for h in headers:
            value = escape(str(row[h]))
            if h == "STATUS":
                value = f'<span class="obj-pending-status {status_class}">{value}</span>'
            html.append(f'<td>{value}</td>')
        html.append('</tr>')
    html.append('</tbody></table></div>')
    st.markdown(''.join(html), unsafe_allow_html=True)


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
        st.markdown(
            f'<div class="obj-history"><div class="obj-history-date">🔒 {escape(display_date)}{actor}</div>'
            f'<div><strong>Atualização do dia:</strong> {phrase_1}</div>'
            f'<div><strong>Próximos tópicos a serem discutidos:</strong> {phrase_2 or "—"}</div>'
            '<div class="obj-lock">Histórico bloqueado para edição.</div></div>', unsafe_allow_html=True
        )
