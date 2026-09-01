from pathlib import Path


def test_styles_no_longer_use_css_inside_f_string():
    source = (Path(__file__).parents[1] / "components" / "styles.py").read_text(encoding="utf-8")
    assert 'st.markdown(\n        f"""' not in source
    assert ":has(.obj-stage-complete-marker)" in source
    assert ".obj-stage-progress.complete" in source
    assert "color: var(--text-color)" in source
