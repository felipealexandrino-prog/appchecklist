from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any
from uuid import uuid4

from config.checklist_schema import (
    CONFIRMATION_FIELDS,
    HEADER_FIELDS,
    SCHEMA_VERSION,
    STAGE_FOOTER_FIELDS,
    STAGES,
)

CHECK_STATUSES = ("vazio", "aguardando_cliente", "ok", "dispensado")

SERVICE_DECISION_IDS = frozenset({"modulo_servicos_sim", "modulo_servicos_nao"})


def stage_check_ids(stage_schema: dict[str, Any], stage_index: int) -> list[str]:
    """IDs dos checks realmente exibidos como itens clicáveis do card."""
    ids: list[str] = []
    rows = list(stage_schema.get("prelude", []))
    for section in stage_schema.get("sections", []):
        rows.extend(section.get("rows", []))
    for row in rows:
        if row.get("type") in {"check", "check_field"}:
            ids.append(row["id"])
        elif row.get("type") == "inline_checks":
            row_ids = [item["id"] for item in row.get("items", [])]
            if stage_index == 2 and set(row_ids) == SERVICE_DECISION_IDS:
                continue
            ids.extend(row_ids)
    return ids


def stage_progress(stage_schema: dict[str, Any], stage_state: dict[str, Any], stage_index: int) -> tuple[int, int]:
    """Ok e Dispensado contam como resolvidos; vazio e A.C não contam."""
    ids = stage_check_ids(stage_schema, stage_index)
    checks = stage_state.get("checks", {})
    resolved = sum(1 for check_id in ids if checks.get(check_id) in ("ok", "dispensado"))
    return resolved, len(ids)


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _stage_defaults(stage_schema: dict[str, Any]) -> dict[str, Any]:
    checks: dict[str, str] = {}
    item_meta: dict[str, dict[str, Any]] = {}
    fields: dict[str, str] = {}

    def consume_rows(rows: list[dict[str, Any]]) -> None:
        for row in rows:
            row_type = row.get("type")
            if row_type in {"check", "check_field"}:
                check_id = row["id"]
                checks[check_id] = "vazio"
                item_meta[check_id] = {"note": "", "responsible": "", "pending_active": False}
                if row_type == "check_field":
                    fields[check_id] = ""
            elif row_type == "inline_checks":
                for item in row.get("items", []):
                    check_id = item["id"]
                    checks[check_id] = "vazio"
                    item_meta[check_id] = {"note": "", "responsible": "", "pending_active": False}
            elif row_type == "field":
                fields[row["id"]] = ""

    consume_rows(stage_schema.get("prelude", []))
    for section in stage_schema.get("sections", []):
        consume_rows(section.get("rows", []))

    result = {
        "id": stage_schema["id"],
        "title": stage_schema["title"],
        "checks": checks,
        "item_meta": item_meta,
        "fields": fields,
        "footer": {field["id"]: "" for field in STAGE_FOOTER_FIELDS},
        "observations": "",
    }
    if stage_schema["id"] == "etapa_03":
        result["service_module"] = ""
    return result


def new_state() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "document_id": str(uuid4()),
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "header": {field["id"]: "" for field in HEADER_FIELDS},
        "stages": [_stage_defaults(stage) for stage in STAGES],
        "confirmation": {field["id"]: "" for field in CONFIRMATION_FIELDS},
        "history": [],
    }


def clone_state(state: dict[str, Any]) -> dict[str, Any]:
    return deepcopy(state)


def touch(state: dict[str, Any]) -> None:
    state["updated_at"] = now_iso()
