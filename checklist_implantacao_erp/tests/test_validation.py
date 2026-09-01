from modules.validators import validate_daily_phrases


def test_only_daily_update_is_required():
    assert len(validate_daily_phrases("", "")) == 1
    assert validate_daily_phrases("ok", "") == []
    assert validate_daily_phrases("feito", "próximo") == []
