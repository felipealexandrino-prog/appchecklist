from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from datetime import datetime
from typing import Any
from uuid import uuid4

from models.checklist_state import touch


def canonical_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def state_digest(state: dict[str, Any]) -> str:
    payload = deepcopy(state)
    payload.pop("updated_at", None)
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def append_history_entry(
    state: dict[str, Any],
    phrase_1: str,
    phrase_2: str,
    finalized_by: str = "",
) -> dict[str, Any]:
    """Append a new immutable historical record.

    Existing entries are deep-copied and never edited by this operation.
    """
    new_state = deepcopy(state)
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    entry_payload = {
        "id": str(uuid4()),
        "timestamp": timestamp,
        "phrase_1": phrase_1.strip(),
        "phrase_2": phrase_2.strip(),
        "finalized_by": finalized_by.strip(),
    }
    entry_payload["checksum"] = hashlib.sha256(
        canonical_json(entry_payload).encode("utf-8")
    ).hexdigest()
    new_state.setdefault("history", []).append(entry_payload)
    touch(new_state)
    return new_state


def verify_history_checksums(state: dict[str, Any]) -> list[str]:
    warnings: list[str] = []
    for index, entry in enumerate(state.get("history", []), start=1):
        expected = entry.get("checksum", "")
        unsigned = {k: v for k, v in entry.items() if k != "checksum"}
        actual = hashlib.sha256(canonical_json(unsigned).encode("utf-8")).hexdigest()
        if expected and expected != actual:
            warnings.append(f"Registro histórico #{index} apresenta checksum divergente.")
    return warnings
