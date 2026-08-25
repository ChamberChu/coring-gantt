"""可玩劇情寫進同一套實驗旗標。"""

from flow.flag_overlap_play import PlayState, current_beat, pick_choice, world_from_play


def _pick(p: PlayState, choice_id: str) -> PlayState:
    beat = current_beat(p)
    for i, c in enumerate(beat.choices):
        if c.id == choice_id:
            nxt = pick_choice(p, i)
            assert nxt is not None
            return nxt
    raise AssertionError(choice_id, [c.id for c in beat.choices])


def test_c_before_a_then_sewer_after_b() -> None:
    p = PlayState()
    p = _pick(p, "alley")
    p = _pick(p, "free")
    assert p.thief_trust and not p.a_open
    w = world_from_play(p)
    assert w["exp.bt.C_thief_trust"].status == "on"
    assert w["exp.bt.A"].status == "absent"
    p = _pick(p, "go")
    p = _pick(p, "help")
    assert p.a_open
    p = _pick(p, "storm")
    p = _pick(p, "ok")
    assert p.lockdown
    w = world_from_play(p)
    assert w["exp.bt.A_house"].status == "off"
    assert w["exp.bt.A_sewer"].status == "on"
    ids = [c.id for c in current_beat(p).choices]
    assert "sewer" in ids


def test_turn_in_no_sewer() -> None:
    p = PlayState()
    p = _pick(p, "alley")
    p = _pick(p, "turn")
    p = _pick(p, "go")
    p = _pick(p, "help")
    p = _pick(p, "storm")
    p = _pick(p, "ok")
    ids = [c.id for c in current_beat(p).choices]
    assert "sewer" not in ids
    assert world_from_play(p)["exp.bt.A_sewer"].status == "absent"


def test_crest_survives_to_palace() -> None:
    p = PlayState()
    p = _pick(p, "tavern")
    p = _pick(p, "help")
    p = _pick(p, "tower")
    p = _pick(p, "see")
    p = _pick(p, "hub")
    p = _pick(p, "storm")
    p = _pick(p, "ok")
    p = _pick(p, "leave")
    p = _pick(p, "years")
    p = _pick(p, "door")
    w = world_from_play(p)
    assert p.crest and p.fallen
    assert "認出了" in current_beat(p).text
    p = _pick(p, "end")
    assert p.royal
    assert world_from_play(p)["exp.bt.E_royal"].status == "on"
    assert w["exp.bt.A_crest"].status == "fact"


if __name__ == "__main__":
    test_c_before_a_then_sewer_after_b()
    test_turn_in_no_sewer()
    test_crest_survives_to_palace()
    print("FLAG OVERLAP PLAY OK")
