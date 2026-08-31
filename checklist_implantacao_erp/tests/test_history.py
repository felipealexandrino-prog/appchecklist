from copy import deepcopy

from models import new_state
from modules.state_manager import append_history_entry, verify_history_checksums


def test_history_append_does_not_mutate_previous_entries():
    state = new_state()
    state = append_history_entry(state, "Dia um concluído.", "Próximo passo um.")
    first = deepcopy(state["history"][0])
    state2 = append_history_entry(state, "Dia dois concluído.", "Próximo passo dois.")

    assert state2["history"][0] == first
    assert len(state2["history"]) == 2
    assert verify_history_checksums(state2) == []
