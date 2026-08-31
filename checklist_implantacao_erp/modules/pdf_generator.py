from __future__ import annotations

import base64
import json
import os
import zlib
from io import BytesIO
from typing import Any

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from config.checklist_schema import (
    APP_NAME,
    BRAND,
    COMPANY_NAME,
    CONFIRMATION_TITLE,
    HEADER_FIELDS,
    HEADER_TITLE,
    HISTORY_TITLE,
    PAGE_TWO_TITLE,
    STAGE_FOOTER_FIELDS,
    STAGE_FOOTER_LABEL,
    STAGES,
)

PAGE_W, PAGE_H = landscape(A4)
MARGIN = 14
FONT = "ObjSans"
FONT_BOLD = "ObjSans-Bold"
FONT_ITALIC = "ObjSans-Italic"


def _register_fonts() -> None:
    global FONT, FONT_BOLD, FONT_ITALIC
    if FONT in pdfmetrics.getRegisteredFontNames():
        return
    paths = {
        FONT: "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf",
        FONT_BOLD: "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
        FONT_ITALIC: "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Oblique.ttf",
    }
    if all(os.path.exists(path) for path in paths.values()):
        for name, path in paths.items():
            pdfmetrics.registerFont(TTFont(name, path))
    else:  # fallback útil em ambientes Linux customizados do Streamlit Cloud
        FONT = "Helvetica"
        FONT_BOLD = "Helvetica-Bold"
        FONT_ITALIC = "Helvetica-Oblique"


_register_fonts()


def _hex(hex_color: str) -> tuple[float, float, float]:
    value = hex_color.lstrip("#")
    return tuple(int(value[i : i + 2], 16) / 255 for i in (0, 2, 4))


def _set_fill(c: canvas.Canvas, color: str) -> None:
    c.setFillColorRGB(*_hex(color))


def _set_stroke(c: canvas.Canvas, color: str) -> None:
    c.setStrokeColorRGB(*_hex(color))


def _string_width(text: str, font: str, size: float) -> float:
    return pdfmetrics.stringWidth(str(text), font, size)


def _fit_font_size(text: str, font: str, max_size: float, min_size: float, max_width: float) -> float:
    size = max_size
    while size > min_size and _string_width(text, font, size) > max_width:
        size -= 0.15
    return max(size, min_size)


def _wrap_width(text: Any, font: str, size: float, max_width: float) -> list[str]:
    value = str(text or "")
    if value == "":
        return [""]
    paragraphs = value.splitlines() or [value]
    result: list[str] = []
    for paragraph in paragraphs:
        words = paragraph.split()
        if not words:
            result.append("")
            continue
        line = words[0]
        for word in words[1:]:
            candidate = f"{line} {word}"
            if _string_width(candidate, font, size) <= max_width:
                line = candidate
            else:
                result.append(line)
                line = word
        result.append(line)
    return result or [""]


def _draw_fitted(c: canvas.Canvas, text: Any, x: float, y: float, max_width: float, *, font: str = FONT, size: float = 5.2, min_size: float = 2.8) -> None:
    value = str(text or "")
    fitted = _fit_font_size(value, font, size, min_size, max_width)
    c.setFont(font, fitted)
    c.drawString(x, y, value)


def _draw_wrapped(c: canvas.Canvas, text: Any, x: float, y_top: float, max_width: float, *, font: str, size: float, leading: float | None = None, max_lines: int | None = None) -> tuple[float, int, bool]:
    leading = leading or size * 1.18
    lines = _wrap_width(text, font, size, max_width)
    clipped = max_lines is not None and len(lines) > max_lines
    visible = lines if max_lines is None else lines[:max_lines]
    c.setFont(font, size)
    for idx, line in enumerate(visible):
        c.drawString(x, y_top - idx * leading, line)
    return y_top - len(visible) * leading, len(visible), clipped


def _draw_brand_header(c: canvas.Canvas, page_label: str) -> float:
    h = 26
    y = PAGE_H - MARGIN - h
    _set_fill(c, BRAND["navy"])
    c.roundRect(MARGIN, y, PAGE_W - 2 * MARGIN, h, 6, fill=1, stroke=0)
    _set_fill(c, BRAND["white"])
    c.setFont(FONT_BOLD, 10.3)
    c.drawString(MARGIN + 11, y + 10, APP_NAME)
    c.setFont(FONT, 6.0)
    c.drawRightString(PAGE_W - MARGIN - 11, y + 10.5, f"{COMPANY_NAME}  |  {page_label}")
    _set_fill(c, BRAND["orange"])
    c.roundRect(MARGIN + 11, y + 4, 68, 2.5, 1.25, fill=1, stroke=0)
    return y


def _draw_labeled_box(c: canvas.Canvas, x: float, y: float, w: float, h: float, label: str, value: str, *, multiline: bool = False) -> None:
    _set_fill(c, BRAND["white"])
    _set_stroke(c, BRAND["border"])
    c.roundRect(x, y, w, h, 3.5, fill=1, stroke=1)
    _set_fill(c, BRAND["muted"])
    c.setFont(FONT_BOLD, 4.5)
    c.drawString(x + 5, y + h - 7.2, label)
    _set_fill(c, BRAND["text"])
    if multiline:
        available_h = h - 11
        size = 5.3
        lines = _wrap_width(value, FONT, size, w - 10)
        while len(lines) * (size * 1.12) > available_h and size > 3.0:
            size -= 0.2
            lines = _wrap_width(value, FONT, size, w - 10)
        c.setFont(FONT, size)
        leading = size * 1.12
        start = y + h - 14
        for idx, line in enumerate(lines):
            if start - idx * leading < y + 3:
                break
            c.drawString(x + 5, start - idx * leading, line)
    else:
        _draw_fitted(c, value, x + 5, y + 4.0, w - 10, size=5.8, min_size=3.0)


def _draw_operational_header(c: canvas.Canvas, state: dict[str, Any], top_y: float) -> float:
    h = 76
    y = top_y - 5 - h
    _set_fill(c, BRAND["surface"])
    _set_stroke(c, BRAND["border"])
    c.roundRect(MARGIN, y, PAGE_W - 2 * MARGIN, h, 5, fill=1, stroke=1)
    _set_fill(c, BRAND["navy"])
    c.setFont(FONT_BOLD, 6.2)
    c.drawString(MARGIN + 7, y + h - 9, HEADER_TITLE)

    header = state.get("header", {})
    x0 = MARGIN + 6
    inner_w = PAGE_W - 2 * MARGIN - 12
    gap = 4
    col_w = (inner_w - 2 * gap) / 3
    box_h = 16.5
    first_y = y + h - 30
    compact = HEADER_FIELDS[:6]
    for idx, field in enumerate(compact):
        row = idx // 3
        col = idx % 3
        bx = x0 + col * (col_w + gap)
        by = first_y - row * (box_h + 3)
        _draw_labeled_box(c, bx, by, col_w, box_h, field["label"], str(header.get(field["id"], "")))

    obs = HEADER_FIELDS[6]
    obs_y = y + 5
    _draw_labeled_box(
        c,
        x0,
        obs_y,
        inner_w,
        20.5,
        obs["label"],
        str(header.get(obs["id"], "")),
        multiline=True,
    )
    return y


def _row_height(row: dict[str, Any], font_size: float, width: float) -> float:
    leading = font_size * 1.14
    row_type = row.get("type")
    if row_type == "check":
        lines = _wrap_width(row["label"], FONT, font_size, width - 9)
        return max(font_size + 1.2, len(lines) * leading) + 0.9
    if row_type == "inline_checks":
        items = row.get("items", [])
        col_w = width / max(1, len(items))
        max_lines = 1
        for item in items:
            max_lines = max(max_lines, len(_wrap_width(item["label"], FONT, font_size, col_w - 8)))
        return max(font_size + 1.2, max_lines * leading) + 0.9
    if row_type == "field":
        return font_size * 1.30 + 1.1
    if row_type == "note":
        note_size = font_size * 0.91
        lines = _wrap_width(row["text"], FONT_ITALIC, note_size, width)
        return len(lines) * (note_size * 1.13) + 1.2
    return leading


def _measure_stage_body(stage_schema: dict[str, Any], font_size: float, width: float) -> float:
    height = 0.0
    objective_size = font_size * 0.94
    objective = f"Objetivo: {stage_schema['objective']}"
    height += len(_wrap_width(objective, FONT, objective_size, width)) * (objective_size * 1.13) + 1.3
    for row in stage_schema.get("prelude", []):
        height += _row_height(row, font_size, width)
    for section in stage_schema.get("sections", []):
        if section.get("title"):
            sec_size = font_size * 0.94
            height += len(_wrap_width(section["title"], FONT_BOLD, sec_size, width)) * (sec_size * 1.08) + 1.0
        for row in section.get("rows", []):
            height += _row_height(row, font_size, width)
    return height


def _stage_font_size(stage_schema: dict[str, Any], width: float, available_h: float) -> float:
    size = 4.75
    while size > 3.35 and _measure_stage_body(stage_schema, size, width) > available_h:
        size -= 0.10
    return max(size, 3.35)


def _draw_check(c: canvas.Canvas, checked: bool, x: float, y_top: float, size: float) -> None:
    box = max(4.1, size + 0.25)
    _set_stroke(c, BRAND["orange"] if checked else BRAND["muted"])
    c.rect(x, y_top - box + 0.5, box, box, fill=0, stroke=1)
    if checked:
        _set_fill(c, BRAND["orange"])
        c.setFont(FONT_BOLD, max(3.6, size * 0.92))
        c.drawString(x + 0.7, y_top - box + 0.7, "X")


def _draw_stage_row(c: canvas.Canvas, stage_state: dict[str, Any], row: dict[str, Any], x: float, y_top: float, width: float, font_size: float) -> float:
    leading = font_size * 1.14
    row_type = row.get("type")
    checks = stage_state.get("checks", {})
    fields = stage_state.get("fields", {})

    if row_type == "check":
        _draw_check(c, bool(checks.get(row["id"], False)), x, y_top, font_size)
        lines = _wrap_width(row["label"], FONT, font_size, width - 9)
        _set_fill(c, BRAND["text"])
        c.setFont(FONT, font_size)
        for idx, line in enumerate(lines):
            c.drawString(x + 8, y_top - font_size + 0.7 - idx * leading, line)
        return y_top - (max(font_size + 1.2, len(lines) * leading) + 0.9)

    if row_type == "inline_checks":
        items = row.get("items", [])
        col_w = width / max(1, len(items))
        max_lines = 1
        for idx, item in enumerate(items):
            bx = x + idx * col_w
            _draw_check(c, bool(checks.get(item["id"], False)), bx, y_top, font_size)
            lines = _wrap_width(item["label"], FONT, font_size, col_w - 8)
            max_lines = max(max_lines, len(lines))
            _set_fill(c, BRAND["text"])
            c.setFont(FONT, font_size)
            for line_idx, line in enumerate(lines):
                c.drawString(bx + 8, y_top - font_size + 0.7 - line_idx * leading, line)
        return y_top - (max(font_size + 1.2, max_lines * leading) + 0.9)

    if row_type == "field":
        label = f"{row['label']}:"
        _set_fill(c, BRAND["text"])
        c.setFont(FONT_BOLD, font_size)
        c.drawString(x, y_top - font_size + 0.7, label)
        label_w = _string_width(label, FONT_BOLD, font_size)
        line_x = x + label_w + 2.2
        line_w = max(8, width - label_w - 2.2)
        _set_stroke(c, BRAND["border"])
        c.line(line_x, y_top - font_size + 0.1, x + width, y_top - font_size + 0.1)
        value = str(fields.get(row["id"], ""))
        if value:
            _set_fill(c, BRAND["text"])
            _draw_fitted(c, value, line_x + 1, y_top - font_size + 1.0, line_w - 2, size=font_size, min_size=2.5)
        return y_top - (font_size * 1.30 + 1.1)

    if row_type == "note":
        note_size = font_size * 0.91
        lines = _wrap_width(row["text"], FONT_ITALIC, note_size, width)
        _set_fill(c, BRAND["muted"])
        c.setFont(FONT_ITALIC, note_size)
        for idx, line in enumerate(lines):
            c.drawString(x, y_top - note_size + 0.5 - idx * note_size * 1.13, line)
        return y_top - (len(lines) * note_size * 1.13 + 1.2)

    return y_top - leading


def _draw_stage_footer(c: canvas.Canvas, stage_state: dict[str, Any], x: float, y: float, w: float, h: float) -> None:
    _set_stroke(c, BRAND["border"])
    c.line(x + 5, y + h, x + w - 5, y + h)
    _set_fill(c, BRAND["muted"])
    c.setFont(FONT_BOLD, 3.45)
    c.drawString(x + 5, y + h - 5.0, STAGE_FOOTER_LABEL)

    footer = stage_state.get("footer", {})
    inner_x = x + 5
    inner_w = w - 10
    col_w = inner_w / 3
    baseline = y + 4.1
    for idx, schema in enumerate(STAGE_FOOTER_FIELDS):
        bx = inner_x + idx * col_w
        label = f"{schema['label']}:"
        _set_fill(c, BRAND["text"])
        c.setFont(FONT_BOLD, 3.35)
        c.drawString(bx, baseline, label)
        label_w = _string_width(label, FONT_BOLD, 3.35)
        value = str(footer.get(schema["id"], ""))
        if value:
            _draw_fitted(c, value, bx + label_w + 1.2, baseline, col_w - label_w - 3, size=3.45, min_size=2.35)
        else:
            _set_stroke(c, BRAND["border"])
            c.line(bx + label_w + 1.2, baseline - 0.5, bx + col_w - 2.5, baseline - 0.5)


def _draw_stage_card(c: canvas.Canvas, stage_schema: dict[str, Any], stage_state: dict[str, Any], x: float, y: float, w: float, h: float) -> None:
    _set_fill(c, BRAND["white"])
    _set_stroke(c, BRAND["border"])
    c.roundRect(x, y, w, h, 4.5, fill=1, stroke=1)

    title_h = 15.0
    footer_h = 15.5
    _set_fill(c, BRAND["navy"])
    c.roundRect(x, y + h - title_h, w, title_h, 4.5, fill=1, stroke=0)
    c.rect(x, y + h - title_h, w, 4.5, fill=1, stroke=0)
    _set_fill(c, BRAND["white"])
    title = stage_schema["title"]
    title_size = _fit_font_size(title, FONT_BOLD, 5.75, 4.1, w - 10)
    c.setFont(FONT_BOLD, title_size)
    c.drawString(x + 5, y + h - 10.3, title)

    body_x = x + 5
    body_w = w - 10
    body_bottom = y + footer_h + 1.7
    body_top = y + h - title_h - 4.0
    available_h = body_top - body_bottom
    font_size = _stage_font_size(stage_schema, body_w, available_h)
    cursor = body_top

    objective_size = font_size * 0.94
    objective = f"Objetivo: {stage_schema['objective']}"
    lines = _wrap_width(objective, FONT, objective_size, body_w)
    _set_fill(c, BRAND["text"])
    c.setFont(FONT, objective_size)
    for idx, line in enumerate(lines):
        c.drawString(body_x, cursor - objective_size + 0.5 - idx * objective_size * 1.13, line)
    cursor -= len(lines) * objective_size * 1.13 + 1.3

    for row in stage_schema.get("prelude", []):
        cursor = _draw_stage_row(c, stage_state, row, body_x, cursor, body_w, font_size)

    for section in stage_schema.get("sections", []):
        if section.get("title"):
            sec_size = font_size * 0.94
            sec_lines = _wrap_width(section["title"], FONT_BOLD, sec_size, body_w)
            _set_fill(c, BRAND["navy"])
            c.setFont(FONT_BOLD, sec_size)
            for idx, line in enumerate(sec_lines):
                c.drawString(body_x, cursor - sec_size + 0.5 - idx * sec_size * 1.08, line)
            cursor -= len(sec_lines) * sec_size * 1.08 + 1.0
        for row in section.get("rows", []):
            cursor = _draw_stage_row(c, stage_state, row, body_x, cursor, body_w, font_size)

    _draw_stage_footer(c, stage_state, x, y, w, footer_h)


def _draw_confirmation(c: canvas.Canvas, state: dict[str, Any], y: float, h: float) -> None:
    _set_fill(c, BRAND["surface"])
    _set_stroke(c, BRAND["border"])
    c.roundRect(MARGIN, y, PAGE_W - 2 * MARGIN, h, 4.5, fill=1, stroke=1)
    _set_fill(c, BRAND["navy"])
    c.setFont(FONT_BOLD, 5.2)
    c.drawString(MARGIN + 7, y + h - 8.5, CONFIRMATION_TITLE)

    conf = state.get("confirmation", {})
    inner_x = MARGIN + 7
    inner_w = PAGE_W - 2 * MARGIN - 14
    baseline1 = y + 17.8
    baseline2 = y + 6.0

    def field_line(label: str, value: str, x: float, baseline: float, width: float) -> None:
        _set_fill(c, BRAND["text"])
        c.setFont(FONT_BOLD, 4.2)
        c.drawString(x, baseline, f"{label}:")
        lw = _string_width(f"{label}:", FONT_BOLD, 4.2)
        _set_stroke(c, BRAND["border"])
        c.line(x + lw + 2, baseline - 0.5, x + width - 2, baseline - 0.5)
        if value:
            _draw_fitted(c, value, x + lw + 3, baseline + 0.2, width - lw - 7, size=4.5, min_size=2.7)

    field_line("Responsável Principal", str(conf.get("responsavel_principal", "")), inner_x, baseline1, inner_w * 0.52)
    field_line("Assinatura", str(conf.get("assinatura_responsavel_principal", "")), inner_x + inner_w * 0.54, baseline1, inner_w * 0.46)
    field_line("Gestor Responsável", str(conf.get("gestor_responsavel", "")), inner_x, baseline2, inner_w * 0.42)
    field_line("Assinatura", str(conf.get("assinatura_gestor_responsavel", "")), inner_x + inner_w * 0.44, baseline2, inner_w * 0.31)
    field_line("Data da Confirmação Final", str(conf.get("data_confirmacao_final", "")), inner_x + inner_w * 0.77, baseline2, inner_w * 0.23)


def _draw_page_one(c: canvas.Canvas, state: dict[str, Any]) -> None:
    header_bottom = _draw_brand_header(c, "Página 1 - Checklist")
    operational_bottom = _draw_operational_header(c, state, header_bottom)

    confirm_h = 36
    confirm_y = MARGIN
    _draw_confirmation(c, state, confirm_y, confirm_h)

    grid_top = operational_bottom - 6
    grid_bottom = confirm_y + confirm_h + 6
    gap_x = 5.5
    gap_y = 5.5
    card_w = (PAGE_W - 2 * MARGIN - 2 * gap_x) / 3
    card_h = (grid_top - grid_bottom - 2 * gap_y) / 3
    stage_states = state.get("stages", [])

    for idx, stage_schema in enumerate(STAGES):
        row = idx // 3
        col = idx % 3
        x = MARGIN + col * (card_w + gap_x)
        y = grid_top - (row + 1) * card_h - row * gap_y
        stage_state = stage_states[idx] if idx < len(stage_states) else {}
        _draw_stage_card(c, stage_schema, stage_state, x, y, card_w, card_h)


def _draw_observation_card(c: canvas.Canvas, stage_schema: dict[str, Any], stage_state: dict[str, Any], x: float, y: float, w: float, h: float) -> bool:
    _set_fill(c, BRAND["white"])
    _set_stroke(c, BRAND["border"])
    c.roundRect(x, y, w, h, 4.5, fill=1, stroke=1)
    _set_fill(c, BRAND["navy"])
    c.setFont(FONT_BOLD, _fit_font_size(stage_schema["title"], FONT_BOLD, 5.4, 4.2, w - 12))
    c.drawString(x + 6, y + h - 10, stage_schema["title"])
    c.line(x + 6, y + h - 14, x + w - 6, y + h - 14)

    text = str(stage_state.get("observations", ""))
    body_top = y + h - 22
    body_bottom = y + 6
    size = 5.1
    lines = _wrap_width(text, FONT, size, w - 12)
    leading = size * 1.18
    max_lines = max(1, int((body_top - body_bottom) / leading))
    overflow = len(lines) > max_lines
    _set_fill(c, BRAND["text"])
    c.setFont(FONT, size)
    for idx, line in enumerate(lines[:max_lines]):
        c.drawString(x + 6, body_top - idx * leading, line)
    if overflow:
        _set_fill(c, BRAND["orange"])
        c.setFont(FONT_ITALIC, 4.1)
        c.drawRightString(x + w - 6, y + 3.2, "continua em página adicional")
    return overflow


def _history_entry_lines(entry: dict[str, Any], size: float, width: float) -> list[tuple[str, str]]:
    timestamp = str(entry.get("timestamp", "")).replace("T", " ")[:16]
    finalized_by = str(entry.get("finalized_by", "")).strip()
    heading = timestamp + (f" - {finalized_by}" if finalized_by else "")
    lines: list[tuple[str, str]] = [("head", heading)]
    for prefix, key in (("1. ", "phrase_1"), ("2. ", "phrase_2")):
        wrapped = _wrap_width(prefix + str(entry.get(key, "")), FONT, size, width)
        lines.extend(("body", line) for line in wrapped)
    return lines


def _draw_history_block(c: canvas.Canvas, history: list[dict[str, Any]], x: float, y: float, w: float, h: float, start_index: int = 0) -> int:
    _set_fill(c, BRAND["surface"])
    _set_stroke(c, BRAND["border"])
    c.roundRect(x, y, w, h, 4.5, fill=1, stroke=1)
    _set_fill(c, BRAND["navy"])
    c.setFont(FONT_BOLD, 5.5)
    c.drawString(x + 7, y + h - 9, HISTORY_TITLE)

    size = 4.25  # menor escala conforme regra de negócio
    leading = size * 1.17
    cursor = y + h - 18
    idx = start_index
    while idx < len(history):
        lines = _history_entry_lines(history[idx], size, w - 16)
        needed = len(lines) * leading + 4
        if cursor - needed < y + 5:
            break
        for kind, line in lines:
            _set_fill(c, BRAND["muted"] if kind == "head" else BRAND["text"])
            c.setFont(FONT_BOLD if kind == "head" else FONT, size if kind == "body" else 4.15)
            c.drawString(x + (7 if kind == "head" else 10), cursor, line)
            cursor -= leading
        _set_stroke(c, BRAND["border"])
        c.line(x + 7, cursor + 1.5, x + w - 7, cursor + 1.5)
        cursor -= 3.2
        idx += 1
    return idx


def _draw_page_two(c: canvas.Canvas, state: dict[str, Any]) -> tuple[list[int], int]:
    header_bottom = _draw_brand_header(c, "Página 2 - Observações")
    _set_fill(c, BRAND["navy"])
    c.setFont(FONT_BOLD, 6.0)
    c.drawString(MARGIN, header_bottom - 11, PAGE_TWO_TITLE)

    top = header_bottom - 18
    history_h = 96
    history_y = MARGIN
    obs_bottom = history_y + history_h + 6
    gap_x = 5.5
    gap_y = 5.5
    card_w = (PAGE_W - 2 * MARGIN - 2 * gap_x) / 3
    card_h = (top - obs_bottom - 2 * gap_y) / 3

    overflow_stages: list[int] = []
    stage_states = state.get("stages", [])
    for idx, stage_schema in enumerate(STAGES):
        row = idx // 3
        col = idx % 3
        x = MARGIN + col * (card_w + gap_x)
        y = top - (row + 1) * card_h - row * gap_y
        stage_state = stage_states[idx] if idx < len(stage_states) else {}
        if _draw_observation_card(c, stage_schema, stage_state, x, y, card_w, card_h):
            overflow_stages.append(idx)

    next_history = _draw_history_block(
        c,
        state.get("history", []),
        MARGIN,
        history_y,
        PAGE_W - 2 * MARGIN,
        history_h,
        0,
    )
    return overflow_stages, next_history


def _draw_text_continuation_page(c: canvas.Canvas, title: str, sections: list[tuple[str, str]], page_no: int) -> list[tuple[str, str]]:
    """Renderiza o máximo possível e devolve somente o conteúdo ainda não impresso."""
    header_bottom = _draw_brand_header(c, f"Continuação {page_no}")
    _set_fill(c, BRAND["navy"])
    c.setFont(FONT_BOLD, 7.2)
    c.drawString(MARGIN, header_bottom - 13, title)

    cursor = header_bottom - 26
    bottom = MARGIN
    size = 6.0
    leading = size * 1.22
    usable_width = PAGE_W - 2 * MARGIN - 16
    remaining: list[tuple[str, str]] = []

    for sec_idx, (heading, text) in enumerate(sections):
        lines = _wrap_width(text, FONT, size, usable_width)
        available_lines = int(max(0, cursor - bottom - 27) / leading)
        if available_lines <= 0:
            remaining.extend(sections[sec_idx:])
            break

        visible = lines[:available_lines]
        rest = lines[available_lines:]
        box_h = 20 + len(visible) * leading
        _set_fill(c, BRAND["surface"])
        _set_stroke(c, BRAND["border"])
        c.roundRect(MARGIN, cursor - box_h + 4, PAGE_W - 2 * MARGIN, box_h, 5, fill=1, stroke=1)
        _set_fill(c, BRAND["navy"])
        c.setFont(FONT_BOLD, 6.3)
        c.drawString(MARGIN + 8, cursor - 7, heading)
        _set_fill(c, BRAND["text"])
        c.setFont(FONT, size)
        text_y = cursor - 18
        for idx, line in enumerate(visible):
            c.drawString(MARGIN + 8, text_y - idx * leading, line)
        cursor -= box_h + 5

        if rest:
            remaining.append((f"{heading} (continuação)", " ".join(rest)))
            remaining.extend(sections[sec_idx + 1 :])
            break

    return remaining


def _draw_history_continuation(c: canvas.Canvas, history: list[dict[str, Any]], start: int, page_no: int) -> int:
    header_bottom = _draw_brand_header(c, f"Histórico - continuação {page_no}")
    return _draw_history_block(
        c,
        history,
        MARGIN,
        MARGIN,
        PAGE_W - 2 * MARGIN,
        header_bottom - MARGIN - 7,
        start,
    )


def _visual_pdf(state: dict[str, Any]) -> bytes:
    output = BytesIO()
    c = canvas.Canvas(output, pagesize=landscape(A4), pageCompression=1)
    c.setTitle(APP_NAME)
    c.setAuthor(COMPANY_NAME)

    _draw_page_one(c, state)
    c.showPage()
    overflow_stages, next_history = _draw_page_two(c, state)

    # Páginas 1 e 2 permanecem o modelo principal. Páginas adicionais só são
    # criadas se observações/histórico digitados pelo usuário excederem a área
    # física, evitando qualquer perda de conteúdo da edição.
    continuation_page = 1
    if overflow_stages:
        c.showPage()
        stage_states = state.get("stages", [])
        pending = [
            (STAGES[idx]["title"], str(stage_states[idx].get("observations", "")))
            for idx in overflow_stages
            if idx < len(stage_states)
        ]
        while pending:
            pending = _draw_text_continuation_page(c, "OBSERVAÇÕES POR ETAPA - CONTINUAÇÃO", pending, continuation_page)
            continuation_page += 1
            if pending:
                c.showPage()

    history = state.get("history", [])
    history_page = 1
    while next_history < len(history):
        c.showPage()
        next_history = _draw_history_continuation(c, history, next_history, history_page)
        history_page += 1

    c.save()
    return output.getvalue()


def generate_pdf(state: dict[str, Any]) -> bytes:
    """Gera A4 Landscape e embute o estado JSON para reimportação determinística."""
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
            "/ChecklistSchemaVersion": str(state.get("schema_version", "")),
            "/ChecklistDocumentId": str(state.get("document_id", "")),
            "/ChecklistStateZ": compressed,
        }
    )

    final = BytesIO()
    writer.write(final)
    return final.getvalue()
