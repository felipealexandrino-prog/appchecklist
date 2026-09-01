from config.checklist_schema import STAGES
from models import new_state, stage_progress


def test_stage_progress_counts_only_ok_and_dispensed():
    state = new_state()
    stage = state["stages"][0]
    resolved, total = stage_progress(STAGES[0], stage, 0)
    assert (resolved, total) == (0, 19)

    ids = list(stage["checks"])
    for idx, check_id in enumerate(ids):
        stage["checks"][check_id] = "ok" if idx % 2 == 0 else "dispensado"

    resolved, total = stage_progress(STAGES[0], stage, 0)
    assert (resolved, total) == (19, 19)

    stage["checks"][ids[0]] = "aguardando_cliente"
    resolved, total = stage_progress(STAGES[0], stage, 0)
    assert (resolved, total) == (18, 19)


def test_service_radio_proxy_checks_are_not_part_of_card_counter():
    state = new_state()
    stage = state["stages"][2]
    resolved, total = stage_progress(STAGES[2], stage, 2)
    assert (resolved, total) == (0, 6)

    stage["checks"]["modulo_servicos_sim"] = "ok"
    stage["checks"]["modulo_servicos_nao"] = "dispensado"
    assert stage_progress(STAGES[2], stage, 2) == (0, 6)

    for check_id in stage["checks"]:
        if check_id not in {"modulo_servicos_sim", "modulo_servicos_nao"}:
            stage["checks"][check_id] = "dispensado"
    assert stage_progress(STAGES[2], stage, 2) == (6, 6)
