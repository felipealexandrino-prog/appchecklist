from modules.validators import validate_daily_phrases


def test_two_phrases_are_required():
    assert len(validate_daily_phrases("", "")) == 2
    assert len(validate_daily_phrases("ok", "")) == 1
    assert validate_daily_phrases("feito", "próximo") == []
