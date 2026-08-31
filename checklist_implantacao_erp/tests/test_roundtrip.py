from models import new_state
from modules.pdf_generator import generate_pdf
from modules.pdf_parser import parse_pdf
from modules.state_manager import append_history_entry


def test_pdf_roundtrip_preserves_state():
    state = new_state()
    state["header"]["cliente"] = "Empresa Teste"
    state["stages"][0]["items"][0]["checked"] = True
    state["stages"][2]["observations"] = "Observação com acentuação: implantação concluída."
    state = append_history_entry(state, "Atualização 1 concluída.", "Próximo passo definido.", "Ana")

    pdf = generate_pdf(state)
    restored, warnings = parse_pdf(pdf)

    assert warnings == []
    assert restored["document_id"] == state["document_id"]
    assert restored["header"]["cliente"] == "Empresa Teste"
    assert restored["stages"][0]["items"][0]["checked"] is True
    assert restored["stages"][2]["observations"] == state["stages"][2]["observations"]
    assert restored["history"][0]["phrase_1"] == "Atualização 1 concluída."
