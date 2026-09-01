from __future__ import annotations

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
