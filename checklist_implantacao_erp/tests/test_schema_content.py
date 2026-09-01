from config.checklist_schema import HEADER_FIELDS, STAGES
from models import new_state


def _all_schema_text() -> str:
    parts = [field["label"] for field in HEADER_FIELDS]
    for stage in STAGES:
        parts.extend([stage["title"], stage["objective"]])
        rows = list(stage.get("prelude", []))
        for section in stage.get("sections", []):
            parts.append(section.get("title", ""))
            rows.extend(section.get("rows", []))
        for row in rows:
            if row.get("type") in {"check", "check_field"}:
                parts.append(row["label"])
            elif row.get("type") == "inline_checks":
                parts.extend(item["label"] for item in row.get("items", []))
            elif row.get("type") == "field":
                parts.append(row["label"])
            elif row.get("type") == "note":
                parts.append(row["text"])
    return "\n".join(parts)


def test_official_content_is_present_without_summary():
    text = _all_schema_text()
    required = [
        "Razão social e CNPJ confirmados",
        "Nº de lojas/usuários conferido com o limite contratado",
        "Concil. bancária",
        "INFRAESTRUTURA DO CLIENTE — TESTADA:",
        "Certificado testado (assinatura de teste)",
        "Local de retirada testado — aparece correto na venda",
        "CNAE de serviço levantado com o cliente",
        "negócios que combinam produto + serviço (ex: salão, estofados, assistência técnica)",
        "Produto teste cadastrado — sequência numérica e dados conferidos com o padrão existente",
        "Caixa aberto e fechado de teste, relatório conferido",
        "NF-e de teste emitida e autorização confirmada",
        "Se o cliente ainda não emite nota, alinhar o fluxo com o contador",
        "Não marcar apenas por ter mostrado — o cliente precisa repetir cada ação sozinho antes da entrega final.",
        "Comprovante térmica/etiqueta impresso e conferido",
        "Processo de implantação encerrado",
    ]
    for item in required:
        assert item in text


def test_complete_schema_has_nine_stages_and_eighty_one_checkboxes():
    state = new_state()
    assert len(state["stages"]) == 9
    assert sum(len(stage["checks"]) for stage in state["stages"]) == 81


def test_every_official_label_is_rendered_on_pdf_page_one():
    from io import BytesIO
    import re
    from pypdf import PdfReader
    from modules.pdf_generator import generate_pdf

    page_text = PdfReader(BytesIO(generate_pdf(new_state()))).pages[0].extract_text() or ""
    normalize = lambda value: re.sub(r"\s+", " ", value).strip()
    normalized_page = normalize(page_text)

    required = [field["label"] for field in HEADER_FIELDS]
    for stage in STAGES:
        required.extend([stage["title"], f"Objetivo: {stage['objective']}"])
        rows = list(stage.get("prelude", []))
        for section in stage.get("sections", []):
            if section.get("title"):
                required.append(section["title"])
            rows.extend(section.get("rows", []))
        for row in rows:
            if row.get("type") == "check":
                required.append(row["label"])
            elif row.get("type") == "check_field":
                required.append(f"{row['label']}:")
            elif row.get("type") == "inline_checks":
                required.extend(item["label"] for item in row.get("items", []))
            elif row.get("type") == "field":
                required.append(f"{row['label']}:")
            elif row.get("type") == "note":
                required.append(row["text"])

    missing = [item for item in required if normalize(item) not in normalized_page]
    assert missing == []
