from __future__ import annotations

from html import escape
from typing import Any

SERVICE_DECISION_IDS = {"modulo_servicos_sim", "modulo_servicos_nao"}


def iter_stage_items(stage_schema: dict[str, Any], stage_index: int) -> list[dict[str, str]]:
    """Retorna os itens clicáveis do checklist na ordem visual, com ID estável E##-##.

    A decisão Sim/Não do módulo de serviços é um controle dedicado (radio), não um
    botão de ciclo de status, portanto não recebe ID de item nem entra nas listas
    de observações/pendências por item.
    """
    items: list[tuple[str, str]] = []
    rows = list(stage_schema.get("prelude", []))
    for section in stage_schema.get("sections", []):
        rows.extend(section.get("rows", []))

    for row in rows:
        row_type = row.get("type")
        if row_type in {"check", "check_field"}:
            items.append((str(row["id"]), str(row["label"])))
        elif row_type == "inline_checks":
            for item in row.get("items", []):
                check_id = str(item.get("id", ""))
                if stage_index == 2 and check_id in SERVICE_DECISION_IDS:
                    continue
                items.append((check_id, str(item.get("label", ""))))

    return [
        {
            "check_id": check_id,
            "label": label,
            "display_id": f"E{stage_index + 1:02d}-{ordinal:02d}",
        }
        for ordinal, (check_id, label) in enumerate(items, start=1)
    ]


def stage_name(stage_schema: dict[str, Any]) -> str:
    title = str(stage_schema.get("title", ""))
    if ". " in title[:4]:
        return title.split(". ", 1)[1]
    return title

def collect_stage_item_observations(
    stage_schema: dict[str, Any], stage_state: dict[str, Any], stage_index: int
) -> list[dict[str, str]]:
    """Observações de itens preenchidas via + Obs, agrupáveis por etapa.

    Esta é a fonte única usada tanto pela interface Streamlit quanto pelo PDF.
    Observações gerais legadas da etapa não entram nesta coleção.
    """
    meta = stage_state.get("item_meta", {})
    result: list[dict[str, str]] = []
    for item in iter_stage_items(stage_schema, stage_index):
        raw_meta = meta.get(item["check_id"], {})
        item_meta = raw_meta if isinstance(raw_meta, dict) else {}
        note = str(item_meta.get("note", "")).strip()
        if not note:
            continue
        result.append({
            "ID": item["display_id"],
            "TÓPICO": item["label"],
            "OBSERVAÇÃO": note,
        })
    return result



def build_observation_card_html(stage_title: str, item_notes: list[dict[str, str]]) -> str:
    """HTML somente leitura do card de observações para a interface Streamlit."""
    entries: list[str] = []
    for item_note in item_notes:
        safe_note = escape(item_note["OBSERVAÇÃO"]).replace("\n", "<br>")
        entries.append(
            '<div class="obj-observation-entry">'
            f'<div class="obj-observation-topic"><strong>{escape(item_note["ID"])} - {escape(item_note["TÓPICO"])}</strong></div>'
            f'<div class="obj-observation-text">{safe_note}</div>'
            '</div>'
        )
    body = ''.join(entries) if entries else (
        '<div class="obj-observation-blank-lines" aria-label="Sem observações nesta etapa">'
        '<span></span><span></span><span></span><span></span><span></span>'
        '</div>'
    )
    return (
        '<div class="obj-observation-card">'
        '<div class="obj-observation-card-accent"></div>'
        f'<div class="obj-observation-card-title">{escape(stage_title)}</div>'
        f'<div class="obj-observation-card-body">{body}</div>'
        '</div>'
    )
