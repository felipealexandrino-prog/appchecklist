from io import BytesIO

from pypdf import PdfReader

from config.checklist_schema import STAGES
from models import new_state
from modules.checklist_items import iter_stage_items
from modules.pdf_generator import _collect_pending, generate_pdf


def test_item_ids_are_stable_inside_stage():
    items = iter_stage_items(STAGES[1], 1)
    assert items[4]["display_id"] == "E02-05"
    assert items[4]["label"] == "Permissões testadas em cada perfil criado"


def test_observation_does_not_become_pending_without_active_flag():
    state = new_state()
    meta = state["stages"][1]["item_meta"]["permissoes_perfil"]
    meta["note"] = "Perfis já configurados por ser do Atacadão"
    assert _collect_pending(state) == []


def test_resolved_item_is_not_pending_even_if_active_note_flag_remains():
    state = new_state()
    stage = state["stages"][1]
    stage["checks"]["permissoes_perfil"] = "ok"
    stage["item_meta"]["permissoes_perfil"] = {
        "note": "Evidência concluída", "responsible": "Analista", "pending_active": True
    }
    assert _collect_pending(state) == []


def test_pdf_groups_item_observations_on_page_two_and_pending_afterwards():
    state = new_state()
    stage2 = state["stages"][1]
    stage2["item_meta"]["permissoes_perfil"]["note"] = "Perfis já configurados por ser do Atacadão"

    stage8 = state["stages"][7]
    stage8["checks"]["nfe_nfce_conferidas"] = "aguardando_cliente"
    stage8["item_meta"]["nfe_nfce_conferidas"]["note"] = "Somente NFE"

    pdf = generate_pdf(state)
    reader = PdfReader(BytesIO(pdf))
    assert len(reader.pages) >= 3

    page2 = reader.pages[1].extract_text() or ""
    assert "E02-05 - Permissões testadas em cada perfil criado" in page2
    assert "Perfis já configurados por ser do Atacadão" in page2
    assert "E08-02 - NF-e e NFC-e de teste emitidas e conferidas" in page2
    assert "Somente NFE" in page2

    pending_text = "\n".join((p.extract_text() or "") for p in reader.pages[2:])
    assert "PENDÊNCIAS DA IMPLANTAÇÃO" in pending_text
    assert "TÓPICO" in pending_text
    assert "E08-02" in pending_text
    assert "Aguardando cliente" in pending_text
    assert "Critério: bloqueado, em andamento, aguardando cliente" in pending_text
    assert "E02-05" not in pending_text
