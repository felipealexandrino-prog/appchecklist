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


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _stage_defaults(stage_schema: dict[str, Any]) -> dict[str, Any]:
    checks: dict[str, str] = {}
    item_meta: dict[str, dict[str, Any]] = {}
    fields: dict[str, str] = {}

    def consume_rows(rows: list[dict[str, Any]]) -> None:
        for row in rows:
            row_type = row.get("type")
            if row_type == "check":
                check_id = row["id"]
                checks[check_id] = "vazio"
                item_meta[check_id] = {"note": "", "responsible": "", "pending_active": False}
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
