from pathlib import Path

from models import new_state
from modules.pdf_generator import _collect_pending
from modules.validators import validate_daily_phrases


def test_status_cycle_buttons_have_no_help_tooltip():
    ui_source = (Path(__file__).parents[1] / "components" / "ui.py").read_text(encoding="utf-8")
    assert 'help="Clique para alternar:' not in ui_source


def test_second_finalization_field_is_optional():
    assert validate_daily_phrases("Atualização registrada", "") == []
    assert validate_daily_phrases("", "Opcional") != []


def test_pending_table_uses_topic_column():
    state = new_state()
    first_id = next(iter(state["stages"][0]["checks"]))
    state["stages"][0]["checks"][first_id] = "aguardando_cliente"
    rows = _collect_pending(state)
    assert rows
    assert "TÓPICO" in rows[0]
    assert "PENDÊNCIA" not in rows[0]
