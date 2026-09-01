from models import new_state
from modules.pdf_generator import generate_pdf
from modules.pdf_parser import parse_pdf
from modules.state_manager import append_history_entry


def test_pdf_roundtrip_preserves_complete_state():
    state = new_state()
    state["header"]["empresa_cliente"] = "Empresa Teste"
    state["header"]["observacoes_particularidades"] = "Atendimento em duas unidades."
    state["stages"][0]["checks"]["razao_social_cnpj_confirmados"] = "aguardando_cliente"
    state["stages"][0]["item_meta"]["razao_social_cnpj_confirmados"] = {"note": "Aguardando cartão CNPJ", "responsible": "Cliente", "pending_active": True}
    state["stages"][0]["fields"]["integracoes"] = "WooCommerce"
    state["stages"][3]["fields"]["responsavel_tratativa"] = "Ana"
    state["stages"][3]["footer"]["inicio"] = "31/08/2026"
    state["stages"][2]["observations"] = "Observação com acentuação: implantação concluída."
    state["confirmation"]["responsavel_principal"] = "Felipe"
    state = append_history_entry(state, "Atualização 1 concluída.", "Próximo passo definido.")

    pdf = generate_pdf(state)
    restored, warnings = parse_pdf(pdf)

    assert warnings == []
    assert restored["document_id"] == state["document_id"]
    assert restored["header"]["empresa_cliente"] == "Empresa Teste"
    assert restored["stages"][0]["checks"]["razao_social_cnpj_confirmados"] == "aguardando_cliente"
    assert restored["stages"][0]["item_meta"]["razao_social_cnpj_confirmados"]["note"] == "Aguardando cartão CNPJ"
    assert restored["stages"][0]["item_meta"]["razao_social_cnpj_confirmados"]["responsible"] == "Cliente"
    assert restored["stages"][0]["fields"]["integracoes"] == "WooCommerce"
    assert restored["stages"][3]["footer"]["inicio"] == "31/08/2026"
    assert restored["stages"][2]["observations"] == state["stages"][2]["observations"]
    assert restored["history"][0]["phrase_1"] == "Atualização 1 concluída."
