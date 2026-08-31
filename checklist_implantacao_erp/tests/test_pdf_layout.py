from io import BytesIO

from pypdf import PdfReader

from models import new_state
from modules.pdf_generator import generate_pdf
from modules.state_manager import append_history_entry


def test_base_pdf_keeps_two_pages_and_daily_history_section():
    state = new_state()
    state = append_history_entry(
        state,
        "Produtos revisados e importados.",
        "Próximo passo: validar emissão fiscal.",
        "Implantador",
    )

    pdf = generate_pdf(state)
    reader = PdfReader(BytesIO(pdf))

    assert len(reader.pages) == 2
    page_two = reader.pages[1].extract_text() or ""
    assert "ATUALIZAÇÕES DIÁRIAS / HISTÓRICO" in page_two
    assert "Produtos revisados e importados." in page_two
    assert "Próximo passo: validar emissão fiscal." in page_two
