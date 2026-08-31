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


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _stage_defaults(stage_schema: dict[str, Any]) -> dict[str, Any]:
    checks: dict[str, bool] = {}
    fields: dict[str, str] = {}

    def consume_rows(rows: list[dict[str, Any]]) -> None:
        for row in rows:
            row_type = row.get("type")
            if row_type == "check":
                checks[row["id"]] = False
            elif row_type == "inline_checks":
                for item in row.get("items", []):
                    checks[item["id"]] = False
            elif row_type == "field":
                fields[row["id"]] = ""

    consume_rows(stage_schema.get("prelude", []))
    for section in stage_schema.get("sections", []):
        consume_rows(section.get("rows", []))

    return {
        "id": stage_schema["id"],
        "title": stage_schema["title"],
        "checks": checks,
        "fields": fields,
        "footer": {field["id"]: "" for field in STAGE_FOOTER_FIELDS},
        "observations": "",
    }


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
