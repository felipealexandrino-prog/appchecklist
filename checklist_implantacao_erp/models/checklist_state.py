from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any
from uuid import uuid4

from config.checklist_schema import HEADER_FIELDS, SCHEMA_VERSION, STAGES


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def new_state() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "document_id": str(uuid4()),
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "header": {key: "" for key, _ in HEADER_FIELDS},
        "stages": [
            {
                "id": stage["id"],
                "title": stage["title"],
                "items": [
                    {
                        "id": f'{stage["id"]}_item_{idx + 1}',
                        "label": label,
                        "checked": False,
                    }
                    for idx, label in enumerate(stage["items"])
                ],
                "observations": "",
            }
            for stage in STAGES
        ],
        "confirmation": {
            "status_dia": "Em andamento",
            "responsavel_implantacao": "",
            "responsavel_cliente": "",
            "confirmado": False,
        },
        "history": [],
    }


def clone_state(state: dict[str, Any]) -> dict[str, Any]:
    return deepcopy(state)


def touch(state: dict[str, Any]) -> None:
    state["updated_at"] = now_iso()
