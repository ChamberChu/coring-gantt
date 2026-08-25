"""旗標重疊實驗：切割／接枝／事實殘留。"""

from flow.flag_overlap_demo import CASE_ID, line_for, visible_cuts, world_at


def test_case_is_not_prologue() -> None:
    assert CASE_ID.startswith("exp.")
    assert "prologue" not in CASE_ID


def test_b_cuts_parts_of_a_not_the_whole() -> None:
    w = world_at("after_b", thief=False, crest=False)
    assert w["exp.bt.A_house"].status == "off"
    assert w["exp.bt.A_guard"].status == "changed"
    assert w["exp.bt.A_tower"].status == "on"
    assert w["exp.bt.A_workshop"].status == "lock"
    assert w["exp.bt.A_sewer"].status == "absent"
    assert w["exp.bt.A"].status == "on"


def test_c_grafts_sewer_only_if_thief_trusted() -> None:
    no = world_at("after_b", thief=False, crest=False)
    yes = world_at("after_b", thief=True, crest=False)
    assert no["exp.bt.A_sewer"].status == "absent"
    assert yes["exp.bt.A_sewer"].status == "on"
    cuts = visible_cuts("after_b", thief=True, crest=False)
    assert any(c.kind == "open" and c.target == "exp.bt.A_sewer" for c in cuts)
    assert not any(c.target == "exp.bt.A_sewer" for c in visible_cuts("after_b", thief=False, crest=False))


def test_d_kills_investigation_keeps_facts() -> None:
    w = world_at("after_d", thief=True, crest=True)
    assert w["exp.bt.A"].status == "permanent_off"
    assert w["exp.bt.A_tower"].status == "permanent_off"
    assert w["exp.bt.A_crest"].status == "fact"
    assert w["exp.bt.A_crest"].live
    assert w["exp.bt.K_black_sun"].status == "fact"


def test_e_reads_dead_event_trace() -> None:
    blind = world_at("after_e", thief=False, crest=False)
    saw = world_at("after_e", thief=False, crest=True)
    assert blind["exp.bt.E_royal"].status == "absent"
    assert saw["exp.bt.E_royal"].status == "on"
    assert any(c.kind == "read" for c in visible_cuts("after_e", thief=False, crest=True))
    assert "認了出來" in line_for("exp.bt.E_royal", saw["exp.bt.E_royal"], "after_e")
    assert "從未見過" in line_for("exp.bt.E_royal", blind["exp.bt.E_royal"], "after_e")


if __name__ == "__main__":
    test_case_is_not_prologue()
    test_b_cuts_parts_of_a_not_the_whole()
    test_c_grafts_sewer_only_if_thief_trusted()
    test_d_kills_investigation_keeps_facts()
    test_e_reads_dead_event_trace()
    print("FLAG OVERLAP DEMO OK")
