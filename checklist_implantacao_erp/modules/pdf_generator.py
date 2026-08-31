from __future__ import annotations

import base64
import json
import textwrap
import zlib
from io import BytesIO
from typing import Any, Iterable

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas

from config.checklist_schema import APP_NAME, BRAND, COMPANY_NAME, HEADER_FIELDS

PAGE_W, PAGE_H = landscape(A4)
MARGIN = 22


def _hex(hex_color: str) -> tuple[float, float, float]:
    value = hex_color.lstrip("#")
    return tuple(int(value[i : i + 2], 16) / 255 for i in (0, 2, 4))


def _set_fill(c: canvas.Canvas, color: str) -> None:
    c.setFillColorRGB(*_hex(color))


def _set_stroke(c: canvas.Canvas, color: str) -> None:
    c.setStrokeColorRGB(*_hex(color))


def _truncate(value: Any, limit: int) -> str:
    text = str(value or "").strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _wrap(text: str, width: int) -> list[str]:
    value = str(text or "").strip()
    if not value:
        return [""]
    return textwrap.wrap(value, width=width, break_long_words=False) or [""]


def _draw_brand_header(c: canvas.Canvas, page_label: str) -> None:
    _set_fill(c, BRAND["navy"])
    c.roundRect(MARGIN, PAGE_H - 57, PAGE_W - (2 * MARGIN), 37, 8, fill=1, stroke=0)
    _set_fill(c, BRAND["white"])
    c.setFont("Helvetica-Bold", 13)
    c.drawString(MARGIN + 14, PAGE_H - 40, APP_NAME)
    c.setFont("Helvetica", 8)
    c.drawRightString(PAGE_W - MARGIN - 14, PAGE_H - 39, f"{COMPANY_NAME}  •  {page_label}")
    _set_fill(c, BRAND["orange"])
    c.roundRect(MARGIN + 13, PAGE_H - 52, 78, 3, 1.5, fill=1, stroke=0)


def _draw_header_fields(c: canvas.Canvas, state: dict[str, Any]) -> float:
    y_top = PAGE_H - 68
    x = MARGIN
    gap = 7
    box_h = 32
    col_w = (PAGE_W - (2 * MARGIN) - gap) / 2
    header = state.get("header", {})
    for idx, (key, label) in enumerate(HEADER_FIELDS):
        row = idx // 2
        col = idx % 2
        bx = x + col * (col_w + gap)
        by = y_top - (row + 1) * box_h - row * 4
        _set_stroke(c, BRAND["border"])
        _set_fill(c, BRAND["white"])
        c.roundRect(bx, by, col_w, box_h, 5, fill=1, stroke=1)
        _set_fill(c, BRAND["muted"])
        c.setFont("Helvetica-Bold", 6.5)
        c.drawString(bx + 7, by + box_h - 10, label.upper())
        _set_fill(c, BRAND["text"])
        c.setFont("Helvetica", 8)
        c.drawString(bx + 7, by + 8, _truncate(header.get(key), 64))
    return y_top - 4 * (box_h + 4) - 5


def _draw_stage_card(c: canvas.Canvas, stage: dict[str, Any], x: float, y: float, w: float, h: float) -> None:
    _set_fill(c, BRAND["white"])
    _set_stroke(c, BRAND["border"])
    c.roundRect(x, y, w, h, 7, fill=1, stroke=1)

    _set_fill(c, BRAND["navy"])
    c.roundRect(x, y + h - 25, w, 25, 7, fill=1, stroke=0)
    c.rect(x, y + h - 25, w, 7, fill=1, stroke=0)
    _set_fill(c, BRAND["white"])
    c.setFont("Helvetica-Bold", 8)
    c.drawString(x + 9, y + h - 16, _truncate(stage.get("title"), 43))

    current_y = y + h - 38
    for item in stage.get("items", []):
        checked = bool(item.get("checked"))
        box_x = x + 9
        box_y = current_y - 2
        _set_stroke(c, BRAND["orange"] if checked else BRAND["muted"])
        c.rect(box_x, box_y, 8, 8, fill=0, stroke=1)
        if checked:
            _set_fill(c, BRAND["orange"])
            c.setFont("Helvetica-Bold", 7.3)
            c.drawString(box_x + 1.2, box_y + 0.7, "X")
        _set_fill(c, BRAND["text"])
        c.setFont("Helvetica", 6.8)
        lines = _wrap(str(item.get("label", "")), 42)[:2]
        for line_idx, line in enumerate(lines):
            c.drawString(x + 22, current_y - 1 - line_idx * 7, line)
        current_y -= 19 if len(lines) > 1 else 16


def _draw_confirmation(c: canvas.Canvas, state: dict[str, Any]) -> None:
    conf = state.get("confirmation", {})
    y = MARGIN
    h = 48
    _set_fill(c, "#F8F9FC")
    _set_stroke(c, BRAND["border"])
    c.roundRect(MARGIN, y, PAGE_W - 2 * MARGIN, h, 6, fill=1, stroke=1)

    _set_fill(c, BRAND["navy"])
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(MARGIN + 10, y + h - 13, "CONFIRMAÇÃO OPERACIONAL")
    _set_fill(c, BRAND["text"])
    c.setFont("Helvetica", 7)
    c.drawString(MARGIN + 10, y + 18, f"Status do dia: {_truncate(conf.get('status_dia'), 24)}")
    c.drawString(MARGIN + 190, y + 18, f"Implantação: {_truncate(conf.get('responsavel_implantacao'), 31)}")
    c.drawString(MARGIN + 400, y + 18, f"Cliente: {_truncate(conf.get('responsavel_cliente'), 31)}")
    checked = "SIM" if conf.get("confirmado") else "NÃO"
    c.drawRightString(PAGE_W - MARGIN - 10, y + 18, f"Confirmado: {checked}")


def _draw_page_one(c: canvas.Canvas, state: dict[str, Any]) -> None:
    _draw_brand_header(c, "Página 1 — Checklist")
    grid_top = _draw_header_fields(c, state)

    gap_x = 7
    gap_y = 7
    grid_bottom = MARGIN + 56
    grid_h = grid_top - grid_bottom
    card_w = (PAGE_W - 2 * MARGIN - 2 * gap_x) / 3
    card_h = (grid_h - 2 * gap_y) / 3

    for idx, stage in enumerate(state.get("stages", [])[:9]):
        row = idx // 3
        col = idx % 3
        x = MARGIN + col * (card_w + gap_x)
        y = grid_top - (row + 1) * card_h - row * gap_y
        _draw_stage_card(c, stage, x, y, card_w, card_h)

    _draw_confirmation(c, state)


def _draw_observation_card(c: canvas.Canvas, stage: dict[str, Any], x: float, y: float, w: float, h: float) -> None:
    _set_fill(c, BRAND["white"])
    _set_stroke(c, BRAND["border"])
    c.roundRect(x, y, w, h, 6, fill=1, stroke=1)
    _set_fill(c, BRAND["navy"])
    c.setFont("Helvetica-Bold", 7.2)
    c.drawString(x + 8, y + h - 13, _truncate(stage.get("title"), 43))
    _set_fill(c, BRAND["text"])
    c.setFont("Helvetica", 6.5)
    lines = _wrap(str(stage.get("observations", "")), 52)
    max_lines = max(1, int((h - 25) / 8))
    for idx, line in enumerate(lines[:max_lines]):
        c.drawString(x + 8, y + h - 26 - idx * 8, line)
    if len(lines) > max_lines:
        c.setFont("Helvetica-Oblique", 6)
        c.drawRightString(x + w - 8, y + 7, "conteúdo excedente preservado no estado interno")


def _history_entry_lines(entry: dict[str, Any]) -> list[str]:
    timestamp = str(entry.get("timestamp", "")).replace("T", " ")[:16]
    finalized_by = str(entry.get("finalized_by", "")).strip()
    heading = f"{timestamp}" + (f" — {finalized_by}" if finalized_by else "")
    lines = [heading]
    lines.extend([f"1) {line}" for line in _wrap(str(entry.get("phrase_1", "")), 105)])
    lines.extend([f"2) {line}" for line in _wrap(str(entry.get("phrase_2", "")), 105)])
    return lines


def _draw_history_block(
    c: canvas.Canvas,
    history: list[dict[str, Any]],
    x: float,
    y: float,
    w: float,
    h: float,
    start_index: int = 0,
) -> int:
    _set_fill(c, "#F8F9FC")
    _set_stroke(c, BRAND["border"])
    c.roundRect(x, y, w, h, 6, fill=1, stroke=1)
    _set_fill(c, BRAND["navy"])
    c.setFont("Helvetica-Bold", 8)
    c.drawString(x + 9, y + h - 14, "ATUALIZAÇÕES DIÁRIAS / HISTÓRICO")

    current_y = y + h - 29
    index = start_index
    while index < len(history):
        entry = history[index]
        lines = _history_entry_lines(entry)
        needed = len(lines) * 7 + 8
        if current_y - needed < y + 8:
            break
        _set_fill(c, BRAND["muted"])
        c.setFont("Helvetica-Bold", 6.2)
        c.drawString(x + 9, current_y, lines[0])
        current_y -= 8
        _set_fill(c, BRAND["text"])
        c.setFont("Helvetica", 6.1)
        for line in lines[1:]:
            c.drawString(x + 13, current_y, line)
            current_y -= 7
        _set_stroke(c, BRAND["border"])
        c.line(x + 9, current_y + 2, x + w - 9, current_y + 2)
        current_y -= 6
        index += 1
    return index


def _draw_page_two(c: canvas.Canvas, state: dict[str, Any]) -> int:
    _draw_brand_header(c, "Página 2 — Observações")
    stages = state.get("stages", [])[:9]
    gap_x = 7
    gap_y = 7
    top = PAGE_H - 68
    history_h = 132
    obs_bottom = MARGIN + history_h + 9
    obs_h_total = top - obs_bottom
    card_w = (PAGE_W - 2 * MARGIN - 2 * gap_x) / 3
    card_h = (obs_h_total - 2 * gap_y) / 3
    for idx, stage in enumerate(stages):
        row = idx // 3
        col = idx % 3
        x = MARGIN + col * (card_w + gap_x)
        y = top - (row + 1) * card_h - row * gap_y
        _draw_observation_card(c, stage, x, y, card_w, card_h)

    return _draw_history_block(
        c,
        state.get("history", []),
        MARGIN,
        MARGIN,
        PAGE_W - 2 * MARGIN,
        history_h,
        0,
    )


def _draw_history_continuation(c: canvas.Canvas, history: list[dict[str, Any]], start: int, page_no: int) -> int:
    _draw_brand_header(c, f"Histórico — continuação {page_no}")
    return _draw_history_block(
        c,
        history,
        MARGIN,
        MARGIN,
        PAGE_W - 2 * MARGIN,
        PAGE_H - MARGIN - 69,
        start,
    )


def _visual_pdf(state: dict[str, Any]) -> bytes:
    output = BytesIO()
    c = canvas.Canvas(output, pagesize=landscape(A4), pageCompression=1)
    c.setTitle(APP_NAME)
    c.setAuthor(COMPANY_NAME)

    _draw_page_one(c, state)
    c.showPage()
    next_history = _draw_page_two(c, state)
    c.showPage()

    history = state.get("history", [])
    continuation = 1
    while next_history < len(history):
        next_history = _draw_history_continuation(c, history, next_history, continuation)
        continuation += 1
        c.showPage()

    c.save()
    return output.getvalue()


def generate_pdf(state: dict[str, Any]) -> bytes:
    """Generate visual PDF and embed the full machine-readable state.

    The PDF remains human-readable, while re-import is deterministic because the
    JSON state is embedded as an attachment and mirrored in compressed metadata.
    """
    raw_pdf = _visual_pdf(state)
    state_json = json.dumps(state, ensure_ascii=False, sort_keys=True).encode("utf-8")
    compressed = base64.b64encode(zlib.compress(state_json, level=9)).decode("ascii")

    reader = PdfReader(BytesIO(raw_pdf))
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)

    writer.add_attachment("checklist_state.json", state_json)
    writer.add_metadata(
        {
            "/Title": APP_NAME,
            "/Author": COMPANY_NAME,
            "/Producer": "Objetivo Sistemas - Checklist Streamlit",
            "/ChecklistSchemaVersion": str(state.get("schema_version", "1.0")),
            "/ChecklistDocumentId": str(state.get("document_id", "")),
            "/ChecklistStateZ": compressed,
        }
    )

    final = BytesIO()
    writer.write(final)
    return final.getvalue()
