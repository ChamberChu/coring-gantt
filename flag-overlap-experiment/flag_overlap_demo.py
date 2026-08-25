"""旗標重疊實驗用例〈鐘樓下的失蹤者〉。

虛構、與序章假組／舞台 runtime／未來旗標實驗室無關。
只供時間軸畫法：事件互相切割、事實在事件死後仍被讀取。
"""

from __future__ import annotations

from dataclasses import dataclass

CASE_ID = "exp.belltower"
CASE_TITLE = "鐘樓下的失蹤者"
CASE_BANNER = "實驗用例 · 非序章假組 · 非旗標實驗室"

KIND_LABEL: dict[str, str] = {
    "world": "世界狀態",
    "event": "事件狀態",
    "relation": "人物關係",
    "knowledge": "知識／事實",
}

KIND_COLOR: dict[str, tuple[int, int, int]] = {
    "world": (196, 118, 72),
    "event": (88, 168, 176),
    "relation": (118, 176, 110),
    "knowledge": (158, 132, 210),
}

CUT_LABEL: dict[str, str] = {
    "close": "封住一條路",
    "change": "同一路徑，內容改變",
    "open": "打開一條新路",
    "permanent_close": "整段永久結束",
    "read": "舊線索再次被讀到",
}

# 時間切片：軸上的「世界已走到這裡」，不是玩家戰鬥時鐘
SLICES: tuple[tuple[str, int, str, str], ...] = (
    ("meet_a", 1, "A：失蹤案開始", "鐘匠失蹤。住宅、守衛、鐘樓等調查方向開始存在；竊賊事件可能更早就發生。"),
    ("after_b", 1, "B：城內戒嚴", "戒嚴只封住部分調查方向，也會改變仍然能進行的內容。"),
    ("after_d", 3, "D：白潮陷落", "失蹤案再也無法繼續，但玩家曾經看見或取得的事實仍然保留。"),
    ("after_e", 5, "E：王宮地下", "多年後，另一個國家的事件仍然能讀到白潮留下的舊線索。"),
)

CHAPTERS: tuple[int, ...] = (1, 3, 5)


@dataclass(frozen=True)
class DemoFlag:
    id: str
    label: str
    kind: str
    parent: str = ""
    never_off: bool = False
    born_slice: str = "meet_a"


FLAGS: tuple[DemoFlag, ...] = (
    DemoFlag("exp.bt.C_thief_trust", "竊賊信任", "relation", never_off=False, born_slice="meet_a"),
    DemoFlag("exp.bt.B_lockdown", "城內戒嚴", "world", born_slice="after_b"),
    DemoFlag("exp.bt.A", "失蹤的鐘匠", "event", born_slice="meet_a"),
    DemoFlag("exp.bt.A_house", "調查住宅", "event", parent="exp.bt.A"),
    DemoFlag("exp.bt.A_guard", "詢問守衛", "event", parent="exp.bt.A"),
    DemoFlag("exp.bt.A_tower", "調查鐘樓", "event", parent="exp.bt.A"),
    DemoFlag("exp.bt.A_workshop", "地下工坊", "event", parent="exp.bt.A"),
    DemoFlag("exp.bt.A_sewer", "地下水道", "event", parent="exp.bt.A"),
    DemoFlag("exp.bt.D_fallen", "白潮城陷落", "world", born_slice="after_d"),
    DemoFlag("exp.bt.A_crest", "看過奇怪紋章", "knowledge", parent="exp.bt.A", never_off=True),
    DemoFlag("exp.bt.A_manuscript", "鐘匠手稿", "knowledge", parent="exp.bt.A", never_off=True),
    DemoFlag("exp.bt.A_daughter", "女兒信任", "relation", parent="exp.bt.A"),
    DemoFlag("exp.bt.K_black_sun", "讀過禁書〈黑日〉", "knowledge", never_off=True, born_slice="meet_a"),
    DemoFlag("exp.bt.E_royal", "識破王室秘密", "event", born_slice="after_e"),
)

BY_ID: dict[str, DemoFlag] = {f.id: f for f in FLAGS}

LANES_A: tuple[str, ...] = (
    "exp.bt.A_house",
    "exp.bt.A_guard",
    "exp.bt.A_tower",
    "exp.bt.A_workshop",
    "exp.bt.A_sewer",
)

FACTS_A: tuple[str, ...] = (
    "exp.bt.A_crest",
    "exp.bt.A_manuscript",
    "exp.bt.A_daughter",
)


@dataclass(frozen=True)
class DemoCut:
    id: str
    at_slice: str
    source: str
    target: str
    kind: str
    note: str
    need: str = ""


CUTS: tuple[DemoCut, ...] = (
    DemoCut(
        "cut_house",
        "after_b",
        "exp.bt.B_lockdown",
        "exp.bt.A_house",
        "close",
        "戒嚴後，舊城區被封鎖，鐘匠住宅的正門進不去了。",
    ),
    DemoCut(
        "cut_guard",
        "after_b",
        "exp.bt.B_lockdown",
        "exp.bt.A_guard",
        "change",
        "守衛還找得到，但戒嚴後不再提供鐘匠線索，只會要求你離開。",
    ),
    DemoCut(
        "cut_sewer",
        "after_b",
        "exp.bt.C_thief_trust",
        "exp.bt.A_sewer",
        "open",
        "如果先前取得孩子的信任，戒嚴後他會告訴你住宅底下還有一條路。",
        need="thief",
    ),
    DemoCut(
        "cut_invest",
        "after_d",
        "exp.bt.D_fallen",
        "exp.bt.A",
        "permanent_close",
        "白潮城陷落後，鐘匠失蹤案再也無法繼續；但已經取得的線索與記憶不會一起消失。",
    ),
    DemoCut(
        "cut_read",
        "after_e",
        "exp.bt.A_crest",
        "exp.bt.E_royal",
        "read",
        "五年後，王宮地下出現相同的紋章。只要玩家當年見過，就能立刻認出來。",
        need="crest",
    ),
)

LINES: dict[str, tuple[str, str]] = {
    "exp.bt.A_guard": (
        "「鐘匠？前幾天好像還看見他往南街走。」",
        "「舊城區已經全面封鎖。鐘匠的事晚點再問吧，現在沒人有空管這個。」",
    ),
    "exp.bt.A_house": ("可以從正門進入鐘匠住宅。", "舊城區遭到封鎖，住宅正門進不去了。"),
    "exp.bt.A_tower": ("鐘樓可以進入。", "戒嚴後鐘樓仍然可以進入。"),
    "exp.bt.A_sewer": ("目前還不知道住宅底下有路。", "「正門有人守，但他們不知道下面也有一條路。」"),
    "exp.bt.E_royal": (
        "石門上刻著一個你從未見過的圖案。",
        "你立刻認了出來。五年前，白潮城那座已經燒毀的鐘樓裡，也刻著一模一樣的圖案。",
    ),
}

_SLICE_ORDER = [s[0] for s in SLICES]


def slice_index(slice_id: str) -> int:
    return _SLICE_ORDER.index(slice_id)


def slice_reached(current: str, needed: str) -> bool:
    return slice_index(current) >= slice_index(needed)


@dataclass(frozen=True)
class FlagView:
    flag: DemoFlag
    status: str  # absent | lock | on | off | changed | permanent_off | fact
    live: bool


def world_at(slice_id: str, *, thief: bool, crest: bool) -> dict[str, FlagView]:
    """某個時間切片上，每面旗看起來怎樣。不是引擎，是畫給人看的狀態。"""
    out: dict[str, FlagView] = {}

    def put(fid: str, status: str) -> None:
        flag = BY_ID[fid]
        live = status in ("on", "changed", "fact")
        if flag.never_off and status in ("off", "permanent_off"):
            status = "fact"
            live = True
        out[fid] = FlagView(flag, status, live)

    put("exp.bt.C_thief_trust", "on" if thief else "absent")
    put("exp.bt.K_black_sun", "fact")
    put("exp.bt.A", "on")
    put("exp.bt.A_house", "on")
    put("exp.bt.A_guard", "on")
    put("exp.bt.A_tower", "on")
    put("exp.bt.A_workshop", "lock")
    put("exp.bt.A_sewer", "absent")
    put("exp.bt.A_crest", "fact" if crest else "absent")
    put("exp.bt.A_manuscript", "fact" if crest else "absent")
    put("exp.bt.A_daughter", "on" if thief or crest else "absent")
    put("exp.bt.B_lockdown", "absent")
    put("exp.bt.D_fallen", "absent")
    put("exp.bt.E_royal", "absent")

    if slice_reached(slice_id, "after_b"):
        put("exp.bt.B_lockdown", "on")
        put("exp.bt.A_house", "off")
        put("exp.bt.A_guard", "changed")
        put("exp.bt.A_tower", "on")
        if thief:
            put("exp.bt.A_sewer", "on")

    if slice_reached(slice_id, "after_d"):
        put("exp.bt.D_fallen", "on")
        put("exp.bt.A", "permanent_off")
        for fid in LANES_A:
            put(fid, "permanent_off")
        if crest:
            put("exp.bt.A_crest", "fact")
            put("exp.bt.A_manuscript", "fact")
        if thief:
            put("exp.bt.A_daughter", "on")

    if slice_reached(slice_id, "after_e"):
        put("exp.bt.E_royal", "on" if crest else "absent")

    return out


def visible_cuts(slice_id: str, *, thief: bool, crest: bool) -> list[DemoCut]:
    shown: list[DemoCut] = []
    for cut in CUTS:
        if not slice_reached(slice_id, cut.at_slice):
            continue
        if cut.need == "thief" and not thief:
            continue
        if cut.need == "crest" and not crest:
            continue
        shown.append(cut)
    return shown


def line_for(fid: str, view: FlagView, slice_id: str = "meet_a") -> str:
    pair = LINES.get(fid)
    if pair is None:
        return ""
    before, after = pair
    if view.status == "permanent_off":
        return "這條調查已經無法繼續，但你先前取得的線索仍然保留。"
    if fid == "exp.bt.A_guard":
        return after if view.status == "changed" else before
    if fid == "exp.bt.A_house":
        return after if view.status == "off" else before
    if fid == "exp.bt.A_tower":
        return after if slice_reached(slice_id, "after_b") and view.status == "on" else before
    if fid in ("exp.bt.A_sewer", "exp.bt.E_royal"):
        return after if view.status == "on" else before
    return before
