from io import BytesIO

from pypdf import PdfReader

from models import new_state
from modules.pdf_generator import generate_pdf
from modules.state_manager import append_history_entry


def test_base_pdf_is_a4_landscape_with_two_main_pages_and_history():
    state = new_state()
    state = append_history_entry(
        state,
        "Produtos revisados e importados.",
        "Próximo passo: validar emissão fiscal.",
    )

    pdf = generate_pdf(state)
    reader = PdfReader(BytesIO(pdf))

    assert len(reader.pages) == 2
    page_one = reader.pages[0].extract_text() or ""
    page_two = reader.pages[1].extract_text() or ""
    assert "01. ADMISSÃO / FICHA CADASTRAL" in page_one
    assert "09. INAUGURAÇÃO / ENTREGA FINAL" in page_one
    assert "CONFIRMAÇÃO GERAL DA IMPLANTAÇÃO" in page_one
    assert "PÁGINA 2 — OBSERVAÇÕES POR ETAPA" in page_two
    assert "Atualizações Diárias / Histórico" in page_two
    assert "Produtos revisados e importados." in page_two
    assert "Próximo passo: validar emissão fiscal." in page_two

    media_box = reader.pages[0].mediabox
    assert float(media_box.width) > float(media_box.height)
