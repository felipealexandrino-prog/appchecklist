from __future__ import annotations

import base64
import json
import re
import zlib
from copy import deepcopy
from io import BytesIO
from typing import Any

from pypdf import PdfReader

try:
    import pdfplumber
except ImportError:  # pypdf continua suficiente para PDFs gerados pelo app
    pdfplumber = None

from config.checklist_schema import SCHEMA_VERSION, STAGES
from models.checklist_state import new_state
from modules.state_manager import verify_history_checksums


class ChecklistPdfError(ValueError):
    pass


def _decode_json(data: bytes | str) -> dict[str, Any]:
    text = data.decode("utf-8") if isinstance(data, bytes) else data
    state = json.loads(text)
    if not isinstance(state, dict):
        raise ChecklistPdfError("O estado interno do PDF não é um objeto JSON válido.")
    return state


def _from_attachment(reader: PdfReader) -> dict[str, Any] | None:
    try:
        attachments = reader.attachments
        candidates = attachments.get("checklist_state.json", [])
        if candidates:
            return _decode_json(candidates[-1])
    except Exception:
        return None
    return None


def _from_metadata(reader: PdfReader) -> dict[str, Any] | None:
    try:
        metadata = reader.metadata or {}
        encoded = metadata.get("/ChecklistStateZ")
        if not encoded:
            return None
        compressed = base64.b64decode(str(encoded).encode("ascii"))
        return _decode_json(zlib.decompress(compressed))
    except Exception:
        return None


def _legacy_text_hint(reader: PdfReader, data: bytes | None = None) -> bool:
    try:
        text = "\n".join((page.extract_text() or "") for page in reader.pages[:2])
        if re.search(r"Checklist Inteligente de Implantação ERP", text, re.I):
            return True
    except Exception:
        pass
    if data is not None and pdfplumber is not None:
        try:
            with pdfplumber.open(BytesIO(data)) as pdf:
                text = "\n".join((p.extract_text() or "") for p in pdf.pages[:2])
            return bool(re.search(r"Checklist Inteligente de Implantação ERP", text, re.I))
        except Exception:
            pass
    return False


def _stage_label_to_id(stage_schema: dict[str, Any]) -> dict[str, str]:
    result: dict[str, str] = {}
    rows: list[dict[str, Any]] = list(stage_schema.get("prelude", []))
    for section in stage_schema.get("sections", []):
        rows.extend(section.get("rows", []))
    for row in rows:
        if row.get("type") in {"check", "check_field"}:
            result[str(row.get("label", "")).strip()] = row["id"]
        elif row.get("type") == "inline_checks":
            for item in row.get("items", []):
                result[str(item.get("label", "")).strip()] = item["id"]
    return result


def _normalize_status(value: Any) -> str:
    if value in ("vazio", "aguardando_cliente", "ok", "dispensado"):
        return str(value)
    # Migração transparente das versões booleanas: True = Ok, False = vazio.
    if isinstance(value, bool):
        return "ok" if value else "vazio"
    return "vazio"


def _merge_current_schema(raw: dict[str, Any], target: dict[str, Any]) -> dict[str, Any]:
    for key in ("document_id", "created_at", "updated_at"):
        if raw.get(key):
            target[key] = raw[key]

    raw_header = raw.get("header", {}) if isinstance(raw.get("header"), dict) else {}
    for key in target["header"]:
        if key in raw_header:
            target["header"][key] = str(raw_header.get(key, ""))

    raw_stage_by_id = {
        str(stage.get("id")): stage
        for stage in raw.get("stages", [])
        if isinstance(stage, dict) and stage.get("id")
    }
    for target_stage in target["stages"]:
        raw_stage = raw_stage_by_id.get(target_stage["id"])
        if not raw_stage:
            continue
        if isinstance(raw_stage.get("checks"), dict):
            for check_id in target_stage["checks"]:
                if check_id in raw_stage["checks"]:
                    target_stage["checks"][check_id] = _normalize_status(raw_stage["checks"][check_id])
        if isinstance(raw_stage.get("item_meta"), dict):
            for check_id in target_stage["item_meta"]:
                raw_meta = raw_stage["item_meta"].get(check_id, {})
                if isinstance(raw_meta, dict):
                    target_stage["item_meta"][check_id] = {
                        "note": str(raw_meta.get("note", "")),
                        "responsible": str(raw_meta.get("responsible", "")),
                        "pending_active": bool(raw_meta.get("pending_active", False)),
                    }
        if isinstance(raw_stage.get("fields"), dict):
            for field_id in target_stage["fields"]:
                if field_id in raw_stage["fields"]:
                    target_stage["fields"][field_id] = str(raw_stage["fields"].get(field_id, ""))
        if isinstance(raw_stage.get("footer"), dict):
            for field_id in target_stage["footer"]:
                if field_id in raw_stage["footer"]:
                    target_stage["footer"][field_id] = str(raw_stage["footer"].get(field_id, ""))
        target_stage["observations"] = str(raw_stage.get("observations", ""))
        if target_stage["id"] == "etapa_03":
            target_stage["service_module"] = str(raw_stage.get("service_module", ""))

    raw_conf = raw.get("confirmation", {}) if isinstance(raw.get("confirmation"), dict) else {}
    for key in target["confirmation"]:
        if key in raw_conf:
            target["confirmation"][key] = str(raw_conf.get(key, ""))

    if isinstance(raw.get("history"), list):
        target["history"] = deepcopy(raw["history"])
    return target

def _migrate_legacy_schema(raw: dict[str, Any], target: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    warnings = [
        "O PDF foi criado por uma versão anterior do checklist e foi migrado para o conteúdo integral atual."
    ]
    for key in ("document_id", "created_at", "updated_at"):
        if raw.get(key):
            target[key] = raw[key]

    old_header = raw.get("header", {}) if isinstance(raw.get("header"), dict) else {}
    header_map = {
        "cliente": "empresa_cliente",
        "responsavel_cliente": "responsavel",
        "implantador": "tecnico_responsavel",
        "data_inicio": "data_inicio",
        "previsao_go_live": "data_entrega",
        "ambiente": "observacoes_particularidades",
    }
    for old_key, new_key in header_map.items():
        if old_header.get(old_key):
            target["header"][new_key] = str(old_header[old_key])

    old_stages = raw.get("stages", []) if isinstance(raw.get("stages"), list) else []
    carried_old_checks = 0
    for idx, target_stage in enumerate(target["stages"]):
        if idx >= len(old_stages) or not isinstance(old_stages[idx], dict):
            continue
        old_stage = old_stages[idx]
        target_stage["observations"] = str(old_stage.get("observations", ""))

        # Só transporta checkups antigos quando o texto é exatamente igual ao
        # checklist integral. Isso evita atribuir semanticamente um check antigo
        # a um item novo diferente apenas por posição.
        label_to_id = _stage_label_to_id(STAGES[idx])
        for old_item in old_stage.get("items", []):
            if not isinstance(old_item, dict):
                continue
            check_id = label_to_id.get(str(old_item.get("label", "")).strip())
            if check_id:
                target_stage["checks"][check_id] = "ok" if bool(old_item.get("checked", False)) else "vazio"
                carried_old_checks += 1

    if old_stages and carried_old_checks == 0:
        warnings.append(
            "Os checkups genéricos da versão antiga não tinham correspondência textual segura com os itens oficiais; "
            "por isso não foram remapeados automaticamente. Observações e histórico foram preservados."
        )

    if isinstance(raw.get("history"), list):
        target["history"] = deepcopy(raw["history"])

    old_conf = raw.get("confirmation", {}) if isinstance(raw.get("confirmation"), dict) else {}
    if old_conf.get("responsavel_implantacao"):
        target["confirmation"]["responsavel_principal"] = str(old_conf["responsavel_implantacao"])

    return target, warnings


def _normalize_state(state: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    target = new_state()
    version = str(state.get("schema_version", ""))
    if version in {SCHEMA_VERSION, "3.1", "3.0", "2.0"}:
        if version == SCHEMA_VERSION:
            warnings = []
        elif version == "3.1":
            warnings = ["PDF da versão 3.1 migrado para 3.2; observações e pendências foram preservadas e os IDs visuais passam a ser estáveis por etapa."]
        elif version == "3.0":
            warnings = ["PDF da versão 3.0 migrado para 3.2; o novo status de Integrações inicia vazio e o texto existente é preservado."]
        else:
            warnings = ["PDF da versão 2.0 migrado: checkboxes marcados foram convertidos para status Ok."]
        return _merge_current_schema(state, target), warnings
    return _migrate_legacy_schema(state, target)


def parse_pdf(data: bytes) -> tuple[dict[str, Any], list[str]]:
    """Restaura PDFs gerados pelo app pelo JSON embutido, sem OCR."""
    try:
        reader = PdfReader(BytesIO(data))
    except Exception as exc:
        raise ChecklistPdfError("Não foi possível abrir o PDF enviado.") from exc

    state = _from_attachment(reader) or _from_metadata(reader)
    if state is None:
        if _legacy_text_hint(reader, data):
            raise ChecklistPdfError(
                "O PDF parece ser um checklist visual, mas não possui o estado estruturado embutido. "
                "A restauração automática fiel exige um PDF previamente exportado por esta aplicação."
            )
        raise ChecklistPdfError(
            "Este PDF não contém o estado estruturado do Checklist Inteligente. "
            "Importe um PDF anteriormente exportado por esta aplicação."
        )

    normalized, migration_warnings = _normalize_state(state)
    warnings = migration_warnings + verify_history_checksums(normalized)
    return normalized, warnings
