"""Group 12: single authoritative STOP interpreter and full state matrix."""
import pytest

from ac11_common import (
    STOP_ABSENT_CONTENT, STOP_ACTIVE, STOP_CLEAR, STOP_EMPTY, STOP_MISSING,
    STOP_UNKNOWN, STOP_UNREADABLE, interpret_stop_content, interpret_stop_file,
    stop_status_blocks,
)
from ac11_governance import GovernanceState, evaluate_policy


@pytest.mark.parametrize("content,exists,expected", [
    (None, False, STOP_MISSING),
    (None, True, STOP_UNREADABLE),
    ("", True, STOP_EMPTY),
    ("STOP", True, STOP_ACTIVE),
    ("  STOP\n", True, STOP_ACTIVE),
    ("ABSENT", True, STOP_ABSENT_CONTENT),
    ("  ABSENT\n", True, STOP_ABSENT_CONTENT),
    ("RESUME", True, STOP_UNKNOWN),
    ("ABSENT_CONTENT", True, STOP_UNKNOWN),
    ("anything", True, STOP_UNKNOWN),
])
def test_stop_content_matrix(content, exists, expected):
    assert interpret_stop_content(content, exists) == expected


@pytest.mark.parametrize("status", [STOP_MISSING, STOP_UNREADABLE, STOP_EMPTY,
                                    STOP_ACTIVE, STOP_ABSENT_CONTENT,
                                    STOP_UNKNOWN])
def test_every_file_status_blocks(status):
    assert stop_status_blocks(status) is True


def test_missing_file_blocks_and_is_not_absent_clear():
    status = interpret_stop_file("D:/definitely/not/a/real/stop_file.txt")
    assert status == STOP_MISSING
    assert status != STOP_CLEAR
    reasons = evaluate_policy(
        GovernanceState(stop_status=status, stop_path="missing"),
        "cfg", "tm")
    assert any("STOP blocks" in r for r in reasons)


def test_one_interpreter_for_all_entry_points(tmp_path):
    p = tmp_path / "stop.txt"
    p.write_text("STOP", encoding="utf-8")
    direct = interpret_stop_file(str(p))
    from ac11_governance import load_authoritative_state
    via_adapter = load_authoritative_state(
        stop_path=str(p), candidate_status_path="x", release_lock_path="y")
    assert direct == via_adapter.stop_status == STOP_ACTIVE
