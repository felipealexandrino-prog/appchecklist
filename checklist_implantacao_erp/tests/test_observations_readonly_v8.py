from io import BytesIO

from pypdf import PdfReader

from config.checklist_schema import STAGES
from models import new_state
from modules.checklist_items import build_observation_card_html, collect_stage_item_observations
from modules.pdf_generator import generate_pdf


def test_collector_uses_only_item_meta_notes():
    state = new_state()
    stage = state["stages"][1]
    stage["item_meta"]["permissoes_perfil"]["note"] = "Perfis já configurados por ser do Atacadão"
    stage["observations"] = "Texto legado que não deve aparecer na grade"

    entries = collect_stage_item_observations(STAGES[1], stage, 1)
    assert entries == [{
        "ID": "E02-05",
        "TÓPICO": "Permissões testadas em cada perfil criado",
        "OBSERVAÇÃO": "Perfis já configurados por ser do Atacadão",
    }]


def test_streamlit_card_html_is_read_only_and_blank_card_has_lines():
    blank = build_observation_card_html(STAGES[0]["title"], [])
    assert "obj-observation-blank-lines" in blank
    assert "textarea" not in blank.lower()
    assert "input" not in blank.lower()

    filled = build_observation_card_html(STAGES[1]["title"], [{
        "ID": "E02-05",
        "TÓPICO": "Permissões testadas em cada perfil criado",
        "OBSERVAÇÃO": "Perfis já configurados por ser do Atacadão",
    }])
    assert "E02-05 - Permissões testadas em cada perfil criado" in filled
    assert "Perfis já configurados por ser do Atacadão" in filled
    assert "textarea" not in filled.lower()


def test_pdf_page_two_ignores_legacy_general_stage_observation():
    state = new_state()
    stage = state["stages"][1]
    stage["item_meta"]["permissoes_perfil"]["note"] = "Observação via + Obs"
    stage["observations"] = "OBSERVAÇÃO LEGADA NÃO IMPRIMIR"

    pdf = generate_pdf(state)
    reader = PdfReader(BytesIO(pdf))
    page_two = reader.pages[1].extract_text() or ""

    assert "E02-05 - Permissões testadas em cada perfil criado" in page_two
    assert "Observação via + Obs" in page_two
    assert "OBSERVAÇÃO LEGADA NÃO IMPRIMIR" not in page_two


def test_render_observations_source_has_no_editable_widget():
    from pathlib import Path
    source = (Path(__file__).parents[1] / "components" / "ui.py").read_text(encoding="utf-8")
    section = source.split("def render_observations", 1)[1].split("def collect_pending_items", 1)[0]
    assert "st.text_area" not in section
    assert "st.text_input" not in section
    assert "st.markdown" in section
