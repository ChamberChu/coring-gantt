"""〈鐘樓下的失蹤者〉可玩劇情。只服務旗標重疊實驗，不進序章。"""

from __future__ import annotations

from dataclasses import dataclass, replace

from flow.flag_overlap_demo import BY_ID, FlagView, slice_reached, world_at


@dataclass
class PlayState:
    node: str = "intro"
    thief_trust: bool = False
    thief_seen: bool = False
    thief_turned: bool = False
    met_lin: bool = False
    a_open: bool = False
    house_entered: bool = False
    guard_asked: bool = False
    sewer_used: bool = False
    workshop_found: bool = False
    crest: bool = False
    manuscript: bool = False
    daughter_trust: bool = False
    black_sun: bool = False
    lockdown: bool = False
    fallen: bool = False
    royal: bool = False
    workshop_tried: bool = False
    book_given: bool = False
    house_blocked_seen: bool = False
    guard_after_b: bool = False
    tower_after_b: bool = False

    def slice_id(self) -> str:
        if self.royal or self.node.startswith("palace"):
            return "after_e"
        if self.fallen:
            return "after_d"
        if self.lockdown:
            return "after_b"
        return "meet_a"


@dataclass(frozen=True)
class PlayChoice:
    id: str
    label: str
    goto: str
    sets: tuple[str, ...] = ()


@dataclass(frozen=True)
class PlayBeat:
    speaker: str
    text: str
    choices: tuple[PlayChoice, ...]


def world_from_play(p: PlayState) -> dict[str, FlagView]:
    """演出當下的旗標長相；比切片預覽多記「還沒開 A」「沒讀過禁書」。"""
    w = world_at(p.slice_id(), thief=p.thief_trust, crest=p.crest)

    def put(fid: str, status: str) -> None:
        flag = BY_ID[fid]
        live = status in ("on", "changed", "fact")
        if flag.never_off and status in ("off", "permanent_off"):
            status = "fact"
            live = True
        w[fid] = FlagView(flag, status, live)

    if not p.thief_trust:
        put("exp.bt.C_thief_trust", "absent")
    if not p.a_open and not p.fallen:
        put("exp.bt.A", "absent")
        put("exp.bt.A_house", "absent")
        put("exp.bt.A_guard", "absent")
        put("exp.bt.A_tower", "absent")
        put("exp.bt.A_workshop", "absent")
        put("exp.bt.A_sewer", "absent")
    if p.workshop_found and p.a_open and not p.fallen:
        put("exp.bt.A_workshop", "on")
    put("exp.bt.A_crest", "fact" if p.crest else "absent")
    put("exp.bt.A_manuscript", "fact" if p.manuscript else "absent")
    put("exp.bt.A_daughter", "on" if p.daughter_trust else "absent")
    put("exp.bt.K_black_sun", "fact" if p.black_sun else "absent")
    if p.royal:
        put("exp.bt.E_royal", "on")
    elif not slice_reached(p.slice_id(), "after_e"):
        put("exp.bt.E_royal", "absent")
    return w


def _house_has_work(p: PlayState) -> bool:
    if not p.manuscript:
        return True
    return not p.workshop_tried and not p.workshop_found


def _tower_has_work(p: PlayState) -> bool:
    return not p.crest or not p.black_sun


def apply_choice(p: PlayState, choice: PlayChoice) -> PlayState:
    nxt = replace(p, node=choice.goto)
    for key in choice.sets:
        if hasattr(nxt, key):
            setattr(nxt, key, True)
    if choice.goto == "workshop_lock" or p.node == "workshop_lock":
        nxt.workshop_tried = True
    if p.node == "house_blocked":
        nxt.house_blocked_seen = True
    if p.node == "give_book":
        nxt.book_given = True
    if p.node == "guard" and p.lockdown:
        nxt.guard_after_b = True
    if p.lockdown and p.node in ("tower", "tower_seen", "tower_book") and choice.goto == "hub":
        nxt.tower_after_b = True
    return nxt


def current_beat(p: PlayState) -> PlayBeat:
    fn = _BEATS.get(p.node)
    if fn is None:
        return PlayBeat("旁白", "（這段實驗劇情還沒有內容。）", (PlayChoice("reset", "從頭再來", "intro"),))
    return fn(p)


def _intro(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "船靠上白潮城時，潮水灰得像鉛。遠處的鐘樓敲著整點，聲音比你記憶裡慢了半拍。\n你只是路過，今晚沒有非做不可的事。",
        (
            PlayChoice("alley", "去南街的小巷看看", "thief"),
            PlayChoice("tavern", "先到碼頭酒館歇一會兒", "tavern"),
        ),
    )


def _thief(p: PlayState) -> PlayBeat:
    extra = "你還沒答應任何人的事。" if not p.a_open else "鈴給你的地址還在口袋裡。"
    return PlayBeat(
        "旁白",
        f"巷底，一個孩子正把偷來的麵包塞進外套。街口傳來守衛的靴聲。\n{extra}",
        (
            PlayChoice("free", "裝作沒看見，讓他走", "thief_free", ("thief_seen", "thief_trust")),
            PlayChoice("pay", "塞幾枚銅幣給他，叫他快走", "thief_pay", ("thief_seen", "thief_trust")),
            PlayChoice("turn", "抓住他，交給守衛", "thief_turn", ("thief_seen", "thief_turned")),
        ),
    )


def _thief_free(p: PlayState) -> PlayBeat:
    nxt = "hub" if p.a_open else "tavern"
    return PlayBeat(
        "雀",
        "孩子愣了一下，回頭看你。沒有道謝，只朝你比了個噤聲的手勢，便鑽進巷子深處。",
        (PlayChoice("go", "繼續往前走", nxt, ("thief_trust",)),),
    )


def _thief_pay(p: PlayState) -> PlayBeat:
    nxt = "hub" if p.a_open else "tavern"
    return PlayBeat(
        "雀",
        "「……你是呆子吧。」他咬了一下銅幣，確認是真的，才迅速鑽進下水口。\n臨走前，他又回頭看了你一眼。",
        (PlayChoice("go", "繼續往前走", nxt, ("thief_trust",)),),
    )


def _thief_turn(p: PlayState) -> PlayBeat:
    nxt = "hub" if p.a_open else "tavern"
    return PlayBeat(
        "南街守衛",
        "「又是這小鬼。」守衛一把接過孩子。\n孩子一路低著頭，直到被帶走都沒有再看你。",
        (PlayChoice("go", "離開巷子", nxt, ("thief_turned",)),),
    )


def _tavern(p: PlayState) -> PlayBeat:
    if p.thief_trust:
        line = (
            "「你剛從南街過來？」穿灰裙的女子朝你看了一眼。\n"
            "「我叫鈴。我父親是城裡的老鐘匠，三天前出門後就沒回來。我正在找他。」"
        )
    elif p.thief_turned:
        line = (
            "女子坐在靠窗的位置，手指扣著杯沿。「南街剛才抓了個孩子。是你把他交給守衛的？」\n"
            "她停了一下。「我叫鈴。我父親是城裡的鐘匠，三天沒回家了。」"
        )
    else:
        line = (
            "酒館裡也聽得見鐘聲。女子抬起頭：「外地人？抱歉，我想請你幫個忙。」\n"
            "「我叫鈴。我父親是白潮城的老鐘匠，三天前出去調鐘，到現在還沒回來。」"
        )
    return PlayBeat(
        "鈴",
        line,
        (
            PlayChoice(
                "help",
                "答應幫她找父親",
                "hub",
                ("met_lin", "a_open", "daughter_trust") if p.thief_trust else ("met_lin", "a_open"),
            ),
            PlayChoice("ask", "先問她父親可能去了哪裡", "tavern_ask", ("met_lin", "a_open")),
        ),
    )


def _tavern_ask(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "鈴",
        "「他住在舊城區。平常一週會上鐘樓兩次，南街的守衛也認識他。」\n"
        "她想了想，又補了一句：「家裡還有一個地下工坊，就在地板下面。但他從來不讓我進去。」",
        (PlayChoice("ok", "記下住宅、守衛和鐘樓", "hub", ("met_lin", "a_open")),),
    )


def _hub(p: PlayState) -> PlayBeat:
    if p.fallen:
        text = "白潮城已經從地圖上消失了。如今你站在另一個國家的王宮裡，卻還記得那裡的潮聲。"
        choices = [PlayChoice("palace", "跟著侍從前往地下", "palace")]
        return PlayBeat("旁白", text, tuple(choices))

    if not p.a_open:
        leftover = [PlayChoice("tavern", "去酒館", "tavern")]
        if not p.thief_seen:
            leftover.append(PlayChoice("alley", "去南街小巷", "thief"))
        return PlayBeat(
            "旁白",
            "天色還早。碼頭酒館亮著燈，南街的小巷則安靜得有些過頭。",
            tuple(leftover),
        )

    bits = ["鈴提過三個地方：父親的住宅、南街守衛，還有鐘樓。"]
    if p.lockdown:
        bits = ["軍隊封鎖了舊城區。鐘樓還在敲，街上的人卻少了大半。"]
    if p.thief_trust and p.lockdown:
        bits.append("你想起那個孩子曾經鑽進下水口。")
    if p.crest:
        bits.append("鐘樓裡那個奇怪的符號一直在你腦中揮不去。")
    choices: list[PlayChoice] = []
    if not p.lockdown:
        if _house_has_work(p):
            choices.append(PlayChoice("house", "去鐘匠住宅", "house"))
        if not p.guard_asked:
            choices.append(PlayChoice("guard", "去問南街守衛", "guard"))
        if _tower_has_work(p):
            choices.append(PlayChoice("tower", "去鐘樓", "tower"))
        if not p.thief_seen:
            choices.append(PlayChoice("alley", "去看看南街小巷的動靜", "thief"))
        choices.append(PlayChoice("storm", "去看看南街為什麼突然吵起來", "lockdown"))
    else:
        if not p.guard_after_b:
            choices.append(PlayChoice("guard", "再去找南街守衛", "guard"))
        if _tower_has_work(p) or not p.tower_after_b:
            choices.append(PlayChoice("tower", "去看看鐘樓還能不能進", "tower"))
        if p.thief_trust:
            if not p.sewer_used:
                choices.append(PlayChoice("sewer", "去下水口找那個孩子", "sewer"))
        elif not p.house_blocked_seen:
            choices.append(PlayChoice("house", "試著從住宅正門進去", "house_blocked"))
        choices.append(PlayChoice("leave", "先離開白潮城", "fallen"))
    if p.manuscript and p.met_lin and not p.book_given:
        choices.append(PlayChoice("back", "把手稿和信帶回去給鈴", "give_book"))
    return PlayBeat("旁白", "\n".join(bits), tuple(choices))


def _house(p: PlayState) -> PlayBeat:
    if p.lockdown and not p.sewer_used:
        return PlayBeat(
            "旁白",
            "舊城區入口已經被鐵鏈封住。住宅前站著兩名持戟守衛，屋裡一片漆黑。",
            (PlayChoice("back", "先離開這裡", "hub"),),
        )
    text = (
        "屋裡沒有人。桌上壓著一封沒寫完的信，墨早就乾了。\n"
        "書架最下層塞著一本沒有書名的冊子；地板上還有一道不自然的縫，旁邊扣著鎖。"
    )
    if p.sewer_used:
        text = "孩子帶你從暗道鑽進廚房。屋裡沒有人，桌上的信和書架底層那本無名冊子都還在。"
    sets = ("house_entered", "manuscript")
    ch: list[PlayChoice] = []
    if not p.manuscript:
        ch.append(PlayChoice("take", "收起信和那本冊子", "house_took", sets))
        if not p.black_sun:
            ch.append(PlayChoice("peek", "先翻開那本無名冊子", "house_book", sets + ("black_sun",)))
    if not p.workshop_tried and not p.workshop_found:
        ch.append(PlayChoice("lock", "檢查地板上的鎖", "workshop_lock"))
    if not ch:
        ch.append(PlayChoice("out", "離開住宅", "hub", ("house_entered",)))
    return PlayBeat("旁白", text, tuple(ch))


def _house_blocked(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "南街守衛",
        "「停下。舊城區已經全面封鎖，現在誰都不能進去。」\n守衛認得你，但沒有打算通融。",
        (PlayChoice("back", "先離開", "hub"),),
    )


def _house_took(p: PlayState) -> PlayBeat:
    more = "信上只寫到一半：『如果我沒回來，別讓鈴碰地下的鎖。紋章……』後面的墨跡戛然而止。"
    return PlayBeat(
        "旁白",
        more + ("\n「紋章」兩個字，讓你想起鐘樓裡那個奇怪的符號。" if p.crest else ""),
        (PlayChoice("out", "帶著東西離開住宅", "hub", ("house_entered", "manuscript")),),
    )


def _house_book(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "冊子沒有頁碼，字跡也不像同一個人留下的。只有一個詞反覆出現：黑日。\n你把冊子合上，卻已經記住了這兩個字。",
        (PlayChoice("out", "合上冊子，離開住宅", "hub", ("black_sun", "manuscript", "house_entered")),),
    )


def _workshop_lock(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "你試著扳動地板上的鎖，卻發現它是從下面反扣的。沒有鑰匙，現在進不了地下工坊。",
        (PlayChoice("back", "先去查別的地方", "hub"),),
    )


def _guard(p: PlayState) -> PlayBeat:
    if p.lockdown:
        if p.thief_turned:
            text = (
                "「你就是剛才把那孩子送來的人？」守衛皺著眉。「執政官遇刺了，舊城全封。\n"
                "鐘匠的事晚點再說，現在沒人有空管這個。」"
            )
        else:
            text = "「舊城區已經全面封鎖。鐘匠的事晚點再問吧，現在沒人有空管這個。」"
        return PlayBeat("南街守衛", text, (PlayChoice("back", "先離開", "hub", ("guard_asked",)),))
    if p.thief_turned:
        text = "「鐘匠？前幾天好像還看見他往南街走。對了，剛才那小鬼是你抓的吧？謝了。」"
    else:
        text = "「鐘匠？前幾天好像還看見他往南街走。」"
    return PlayBeat("南街守衛", text, (PlayChoice("back", "道謝離開", "hub", ("guard_asked",)),))


def _tower(p: PlayState) -> PlayBeat:
    if p.fallen:
        return PlayBeat("旁白", "鐘樓已經不在了。", (PlayChoice("back", "離開", "hub"),))
    lockdown = "戒嚴的守衛沒有封鐘樓入口。" if p.lockdown else "石階上沾著幾道乾掉的機油。"
    text = (
        f"{lockdown}\n"
        "調鐘台內側刻著一個奇怪的圖案：一道彎鉤環著圓心。它不像工匠留下的記號。"
    )
    ch: list[PlayChoice] = []
    if not p.crest:
        ch.append(PlayChoice("see", "把這個符號記下來", "tower_seen", ("crest",)))
    if not p.black_sun:
        ch.append(PlayChoice("book", "翻翻角落那本被油浸過的冊子", "tower_book", ("crest", "black_sun")))
    ch.append(PlayChoice("leave", "先離開鐘樓", "hub"))
    return PlayBeat("旁白", text, tuple(ch))


def _tower_seen(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "你盯著那個符號看了好一會兒，直到能在腦中把它完整畫出來。",
        (PlayChoice("hub", "回到街上", "hub", ("crest",)),),
    )


def _tower_book(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "冊子的日期被油漬蓋住了，內頁只反覆寫著兩個字：黑日。\n你把書放回去，但已經記住了這個詞。",
        (PlayChoice("hub", "把冊子放回原處", "hub", ("crest", "black_sun")),),
    )


def _lockdown(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "南街突然有人奔跑，遠處傳來「執政官遇刺」的喊聲。接著是整隊士兵衝進舊城。\n"
        "鐵鏈很快封住住宅區的入口。鐘樓沒有被封，但住宅那一帶已經進不去了。",
        (PlayChoice("ok", "先看看還有哪些地方能去", "hub", ("lockdown",)),),
    )


def _sewer(p: PlayState) -> PlayBeat:
    if not p.thief_trust:
        return PlayBeat("旁白", "下水口附近只有潮濕的臭味，沒有任何動靜。", (PlayChoice("back", "離開", "hub"),))
    if p.sewer_used:
        return PlayBeat(
            "旁白",
            "下水口還在，但那條暗道你已經走過了。",
            (PlayChoice("back", "離開", "hub"),),
        )
    return PlayBeat(
        "雀",
        "「你想進老鐘匠家，對吧？」孩子忽然從下水口探出頭。\n"
        "「正門有人守，但他們不知道下面也有一條路。」",
        (
            PlayChoice("go", "跟著他走地下水道", "house", ("sewer_used", "workshop_found")),
            PlayChoice("no", "現在先不進去", "hub"),
        ),
    )


def _give_book(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "鈴",
        "她沒有立刻哭，只是把父親的信重新摺好。看到「別讓鈴碰地下的鎖」那一句時，她的手停了很久。\n"
        "「謝謝你把這些帶回來。至少我知道他真的留下了什麼。」",
        (PlayChoice("hub", "向鈴道別，繼續調查", "hub", ("daughter_trust", "manuscript")),),
    )


def _fallen(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "你離開白潮城三年後，才收到城市陷落的消息。鐘樓在戰火裡燒毀，舊城區也塌進了潮水。\n"
        "那場失蹤案已經不可能再查下去，但你當年看見、讀到的東西還留在記憶裡。",
        (PlayChoice("years", "兩年後……", "exile", ("fallen",)),),
    )


def _exile(p: PlayState) -> PlayBeat:
    extra = "偶爾，你還會想起鐘樓上的那個符號。" if p.crest else "偶爾，你還會想起白潮城慢了半拍的鐘聲。"
    return PlayBeat(
        "旁白",
        f"異國王宮的地下走廊又長又冷。{extra}",
        (PlayChoice("door", "跟著侍從走到一扇地下石門前", "palace", ("fallen",)),),
    )


def _palace(p: PlayState) -> PlayBeat:
    if p.crest:
        text = (
            "石門上刻著一道彎鉤環著圓心。\n"
            "你立刻認了出來。五年前，白潮城那座已經燒毀的鐘樓裡，也刻著一模一樣的圖案。"
        )
        ch = (PlayChoice("end", "告訴侍從你見過這個符號", "ending", ("royal",)),)
    else:
        text = "石門上刻著一個你從未見過的圖案。侍從示意你讓開，你便退到一旁。"
        ch = (PlayChoice("end", "讓開位置", "ending"),)
    if p.black_sun:
        text += "\n你又想起〈黑日〉裡反覆出現的那個圓。"
    return PlayBeat("旁白", text, ch)


def _ending(p: PlayState) -> PlayBeat:
    parts = ["這段故事先停在這裡。右側時間軸會整理你一路留下的選擇與痕跡。"]
    if p.thief_trust and p.lockdown:
        parts.append("你當年放走的孩子，在戒嚴後替你指出了一條原本不知道的路。")
    if p.thief_turned and p.lockdown:
        parts.append("你把孩子交給守衛後，戒嚴時也沒有人來告訴你地下水道的入口。")
    if p.royal:
        parts.append("白潮城和鐘樓都已經消失，但你記住的紋章在五年後再次出現。")
    if p.black_sun:
        parts.append("你曾讀過〈黑日〉；多年之後，你仍然記得其中的圖案。")
    if p.daughter_trust:
        parts.append("你把鐘匠留下的東西交還給鈴，她記得這件事。")
    return PlayBeat(
        "旁白",
        "\n".join(parts),
        (PlayChoice("reset", "從頭再走一次", "intro"),),
    )


_BEATS = {
    "intro": _intro,
    "thief": _thief,
    "thief_free": _thief_free,
    "thief_pay": _thief_pay,
    "thief_turn": _thief_turn,
    "tavern": _tavern,
    "tavern_ask": _tavern_ask,
    "hub": _hub,
    "house": _house,
    "house_blocked": _house_blocked,
    "house_took": _house_took,
    "house_book": _house_book,
    "workshop_lock": _workshop_lock,
    "guard": _guard,
    "tower": _tower,
    "tower_seen": _tower_seen,
    "tower_book": _tower_book,
    "lockdown": _lockdown,
    "sewer": _sewer,
    "give_book": _give_book,
    "fallen": _fallen,
    "exile": _exile,
    "palace": _palace,
    "ending": _ending,
}


def reset_play() -> PlayState:
    return PlayState()


def pick_choice(p: PlayState, index: int) -> PlayState | None:
    beat = current_beat(p)
    if index < 0 or index >= len(beat.choices):
        return None
    nxt = apply_choice(p, beat.choices[index])
    if nxt.node == "intro" and beat.choices[index].id == "reset":
        return reset_play()
    return nxt