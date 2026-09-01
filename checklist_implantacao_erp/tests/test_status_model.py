from models import new_state
from modules.pdf_generator import _collect_pending


def test_new_check_items_start_empty_and_have_metadata():
    state = new_state()
    stage = state["stages"][0]
    assert stage["checks"]["razao_social_cnpj_confirmados"] == "vazio"
    assert stage["item_meta"]["razao_social_cnpj_confirmados"] == {
        "note": "", "responsible": "", "pending_active": False
    }


def test_pending_collection_uses_waiting_or_active_note():
    state = new_state()
    stage = state["stages"][0]
    stage["checks"]["segmento_definido"] = "aguardando_cliente"
    stage["item_meta"]["segmento_definido"]["responsible"] = "Cliente"
    stage["item_meta"]["razao_social_cnpj_confirmados"] = {
        "note": "Validar razão social", "responsible": "Técnico", "pending_active": True
    }
    rows = _collect_pending(state)
    assert len(rows) == 2
    assert {r["STATUS"] for r in rows} == {"Aguardando cliente", "Em aberto"}
