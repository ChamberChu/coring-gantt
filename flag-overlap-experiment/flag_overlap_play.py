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
    """演出當下的旗標長相；比切片預覽多記『還沒開 A』『沒讀過禁書』。"""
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


def apply_choice(p: PlayState, choice: PlayChoice) -> PlayState:
    nxt = replace(p, node=choice.goto)
    for key in choice.sets:
        if hasattr(nxt, key):
            setattr(nxt, key, True)
    return nxt


def current_beat(p: PlayState) -> PlayBeat:
    fn = _BEATS.get(p.node)
    if fn is None:
        return PlayBeat("旁白", "（實驗劇情走到沒寫的節點。）", (PlayChoice("reset", "從頭再來", "intro"),))
    return fn(p)


def _intro(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "船靠上白潮城的時候，潮水是灰的。鐘樓還在敲，可是比你記憶裡慢半拍。\n你沒有要辦的正事。只是路過。",
        (
            PlayChoice("alley", "先鑽進南街的窄巷", "thief"),
            PlayChoice("tavern", "先去碼頭邊的酒館歇腳", "tavern"),
        ),
    )


def _thief(p: PlayState) -> PlayBeat:
    extra = "你還不知道城裡有誰在等人。" if not p.a_open else "口袋裡還留著鈴說的地址。"
    return PlayBeat(
        "旁白",
        f"巷底一個孩子把麵包塞進衣服。守衛的靴子聲從街口過來。\n{extra}",
        (
            PlayChoice("free", "假裝沒看見，讓他走", "thief_free", ("thief_seen", "thief_trust")),
            PlayChoice("pay", "把幾枚銅幣塞過去，叫他快跑", "thief_pay", ("thief_seen", "thief_trust")),
            PlayChoice("turn", "抓住他，交給守衛", "thief_turn", ("thief_seen", "thief_turned")),
        ),
    )


def _thief_free(p: PlayState) -> PlayBeat:
    nxt = "hub" if p.a_open else "tavern"
    return PlayBeat(
        "雀",
        "孩子回頭看你一眼。沒道謝。只比了一個很淺的手勢，像怕被聽見。\n然後人就沒了。",
        (PlayChoice("go", "繼續往前走", nxt, ("thief_trust",)),),
    )


def _thief_pay(p: PlayState) -> PlayBeat:
    nxt = "hub" if p.a_open else "tavern"
    return PlayBeat(
        "雀",
        "「……你是呆子。」他把幣咬一口，確認是真的，才鑽進下水口。\n水聲很輕。你沒記住他的臉，只記住那一下咬。",
        (PlayChoice("go", "繼續往前走", nxt, ("thief_trust",)),),
    )


def _thief_turn(p: PlayState) -> PlayBeat:
    nxt = "hub" if p.a_open else "tavern"
    return PlayBeat(
        "南街守衛",
        "「又是這一個。」守衛接過孩子，語氣像在收一件舊物。\n孩子沒看你。你忽然覺得自己做對了，又說不上來為什麼發悶。",
        (PlayChoice("go", "離開巷子", nxt, ("thief_turned",)),),
    )


def _tavern(p: PlayState) -> PlayBeat:
    if p.thief_trust:
        line = (
            "穿灰裙的女子把酒杯轉了一圈。「你剛從南街來？眼神不像會報官的人。」\n"
            "她說父親是城裡的老鐘匠，三天沒回家。她叫鈴。"
        )
    elif p.thief_turned:
        line = (
            "女子坐在靠窗的位置，手指扣著杯沿。「南街剛才一陣吵。你看見了？」\n"
            "沒等你答，她說父親是鐘匠，三天沒回來。她叫鈴。"
        )
    else:
        line = (
            "酒館裡鐘聲滲進來，慢半拍。女子抬眼：「外地人？……能不能聽我說一句。」\n"
            "她父親是白潮的老鐘匠。三天前出門調鐘，沒再回來。她叫鈴。"
        )
    return PlayBeat(
        "鈴",
        line,
        (
            PlayChoice(
                "help",
                "答應幫她找",
                "hub",
                ("met_lin", "a_open", "daughter_trust") if p.thief_trust else ("met_lin", "a_open"),
            ),
            PlayChoice("ask", "先問她最後一次看見父親在哪", "tavern_ask", ("met_lin", "a_open")),
        ),
    )


def _tavern_ask(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "鈴",
        "「住宅在舊城區。鐘樓他一週要爬兩次。守衛……南街那個，有時候會跟他打招呼。」\n"
        "她停一下。「地下工坊他從不讓我進。鎖在家裡地板下面。」",
        (PlayChoice("ok", "把這三處記住", "hub", ("met_lin", "a_open")),),
    )


def _hub(p: PlayState) -> PlayBeat:
    if p.fallen:
        text = "白潮已經不在地圖上了。你站在另一個國家的走廊裡，潮聲卻還在耳朵裡。"
        choices = [PlayChoice("palace", "王宮地下有一扇門", "palace")]
        if p.manuscript and not p.daughter_trust:
            pass
        return PlayBeat("旁白", text, tuple(choices))

    if not p.a_open:
        return PlayBeat(
            "旁白",
            "你還可以再轉一轉。酒館的燈是暖的；南街的巷是濕的。",
            (
                PlayChoice("tavern", "去酒館", "tavern"),
                PlayChoice("alley", "去南街窄巷", "thief") if not p.thief_seen else PlayChoice("wait", "在碼頭發呆", "hub"),
            ),
        )

    bits = ["鈴給的三個方向還在。"]
    if p.lockdown:
        bits = ["軍隊封了舊城區。鐘還在敲，只是沒人再對時。"]
    if p.thief_trust and p.lockdown:
        bits.append("你總覺得下水口那一帶，有人在等。")
    if p.crest:
        bits.append("鐘樓裡那個符號，洗不掉。")
    choices: list[PlayChoice] = []
    if not p.lockdown:
        choices.append(PlayChoice("house", "去鐘匠住宅", "house"))
        choices.append(PlayChoice("guard", "去問南街守衛", "guard"))
        choices.append(PlayChoice("tower", "去鐘樓", "tower"))
        if not p.thief_seen:
            choices.append(PlayChoice("alley", "南街巷子好像有動靜", "thief"))
        choices.append(PlayChoice("storm", "跟著人群看南街在吵什麼", "lockdown"))
    else:
        choices.append(PlayChoice("guard", "再去找守衛", "guard"))
        choices.append(PlayChoice("tower", "鐘樓還能上嗎", "tower"))
        if p.thief_trust:
            choices.append(PlayChoice("sewer", "去下水口附近看看", "sewer"))
        else:
            choices.append(PlayChoice("house", "仍想闖住宅正門", "house_blocked"))
        choices.append(PlayChoice("leave", "先離開白潮城", "fallen"))
    if p.manuscript and p.met_lin:
        choices.append(PlayChoice("back", "把手稿帶回酒館給鈴", "give_book"))
    return PlayBeat("旁白", "\n".join(bits), tuple(choices))


def _house(p: PlayState) -> PlayBeat:
    if p.lockdown and not p.sewer_used:
        return PlayBeat(
            "旁白",
            "舊城區拉起鐵鏈。正門兩名持戟的人。窗是黑的。",
            (PlayChoice("back", "退回去", "hub"),),
        )
    text = (
        "地板有一塊縫，鎖還在。桌上壓著未寫完的信，墨乾了。\n"
        "牆邊書架最下層，一本沒書名的冊子，邊角油亮。"
    )
    if p.sewer_used:
        text = "小孩說的暗門通到灶下。屋子裡沒有人。信還在。那本油亮的冊子也在。"
    sets = ("house_entered", "manuscript")
    ch: list[PlayChoice] = [
        PlayChoice("take", "把冊子和信收起來", "house_took", sets),
    ]
    if not p.black_sun:
        ch.append(PlayChoice("peek", "翻開那本沒書名的", "house_book", sets + ("black_sun",)))
    ch.append(PlayChoice("lock", "去扳地板那把鎖", "workshop_lock"))
    return PlayBeat("旁白", text, tuple(ch))


def _house_blocked(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "南街守衛",
        "「現在不是問這種事情的時候。舊城區全面封鎖。」\n他認得你的臉，可是不認得你的問題。",
        (PlayChoice("back", "走開", "hub"),),
    )


def _house_took(p: PlayState) -> PlayBeat:
    more = "信上只寫：若我未歸，不要讓鈴碰地下的鎖。紋章……到此墨斷了。"
    return PlayBeat(
        "旁白",
        more + ("你好像在哪裡看過類似的彎鉤。" if p.crest else ""),
        (PlayChoice("out", "離開住宅", "hub", ("house_entered", "manuscript")),),
    )


def _house_book(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "書頁沒有頁碼。只有一個反覆出現的詞：黑日。\n你合上的時候，知道自己不會再忘掉。人也沒辦法假裝沒讀過。",
        (PlayChoice("out", "把書當作沒存在過——失敗了", "hub", ("black_sun", "manuscript", "house_entered")),),
    )


def _workshop_lock(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "鎖是從下面反扣的。你沒有鑰匙。工坊還在地板底下，像一句不肯說完的話。",
        (PlayChoice("back", "先不管它", "hub"),),
    )


def _guard(p: PlayState) -> PlayBeat:
    if p.lockdown:
        if p.thief_turned:
            text = (
                "「你就是送那小孩來的？」守衛搖頭。「執政官遇刺了。舊城全封。\n"
                "鐘匠？現在不是問這種事情的時候。」"
            )
        else:
            text = "「現在不是問這種事情的時候。舊城區全面封鎖。」"
        return PlayBeat("南街守衛", text, (PlayChoice("back", "退去", "hub", ("guard_asked",)),))
    if p.thief_turned:
        text = "「鐘匠？前幾天好像還看見他往南街走。對了，謝謝你把那小鬼送來。」"
    else:
        text = "「鐘匠？前幾天好像還看見他往南街走。」"
    return PlayBeat("南街守衛", text, (PlayChoice("back", "道謝離開", "hub", ("guard_asked",)),))


def _tower(p: PlayState) -> PlayBeat:
    if p.fallen:
        return PlayBeat("旁白", "鐘樓已經不在了。", (PlayChoice("back", "……", "hub"),))
    lockdown = "戒嚴的人沒封這裡。他們要的是街道，不是高度。" if p.lockdown else "階梯上有乾掉的油。"
    text = (
        f"{lockdown}\n"
        "調鐘台內側刻著一個彎鉤抱圓的符號。你看了太久。眼睛裡像進了沙子。"
    )
    ch = [PlayChoice("see", "把這個符號記住", "tower_seen", ("crest",))]
    if not p.black_sun:
        ch.append(PlayChoice("book", "角落還有一本被油浸過的冊子", "tower_book", ("crest", "black_sun")))
    ch.append(PlayChoice("leave", "先下去", "hub"))
    return PlayBeat("旁白", text, tuple(ch))


def _tower_seen(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "你走下樓的時候，符號還貼在眼皮內側。它不像裝飾。像一句警告，寫給會回來的人。",
        (PlayChoice("hub", "回到街上", "hub", ("crest",)),),
    )


def _tower_book(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "冊子內頁只有兩個字，反覆寫：黑日。油漬蓋住日期。\n你讀過了。這件事沒有關的方法。",
        (PlayChoice("hub", "把冊子放回原處——手卻記得", "hub", ("crest", "black_sun")),),
    )


def _lockdown(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "南街有人跑。有人喊執政官的名字。鎧甲聲把鐘聲蓋過去。\n"
        "舊城區在你眼前被鐵鏈拉上。住宅那條路先死。鐘樓還露在天上。",
        (PlayChoice("ok", "世界沒有在等你", "hub", ("lockdown",)),),
    )


def _sewer(p: PlayState) -> PlayBeat:
    if not p.thief_trust:
        return PlayBeat("旁白", "下水口只有氣味。", (PlayChoice("back", "離開", "hub"),))
    return PlayBeat(
        "雀",
        "「你是不是想進老鐘匠家？」孩子從槽口探出半顆頭。\n"
        "「守衛守著正門，但他們不知道下面有路。」",
        (
            PlayChoice("go", "跟著他走", "house", ("sewer_used", "workshop_found")),
            PlayChoice("no", "現在不進去", "hub"),
        ),
    )


def _give_book(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "鈴",
        "她沒有立刻哭。她把信疊好，手停在「不要讓鈴碰」那一行。\n"
        "「你還肯回來告訴我。這就夠了。」",
        (PlayChoice("hub", "把剩下的路留給自己", "hub", ("daughter_trust", "manuscript")),),
    )


def _fallen(_p: PlayState) -> PlayBeat:
    return PlayBeat(
        "旁白",
        "你離開的第三年，白潮陷落的消息才追上你。鐘樓先燒。舊城塌進潮裡。\n"
        "調查已經回不去了。你記得的那些，沒有跟著燒完。",
        (PlayChoice("years", "再過兩年", "exile", ("fallen",)),),
    )


def _exile(p: PlayState) -> PlayBeat:
    extra = "有時你會夢見那個彎鉤。" if p.crest else "有時你只記得鐘慢半拍。"
    return PlayBeat(
        "旁白",
        f"另一個國家的王宮很大，走廊不認人。{extra}",
        (PlayChoice("door", "有人帶你去地下一扇門", "palace", ("fallen",)),),
    )


def _palace(p: PlayState) -> PlayBeat:
    if p.crest:
        text = (
            "門上刻著彎鉤抱圓。\n"
            "你認出了這個圖案。五年前，白潮城那座已經燒毀的鐘樓裡，也刻著一模一樣的東西。"
        )
        ch = (PlayChoice("end", "把話說出口", "ending", ("royal",)),)
    else:
        text = "門上刻著陌生的圖案。侍從等你讓路。你讓了。"
        ch = (PlayChoice("end", "當作沒看見", "ending"),)
    if p.black_sun:
        text += "\n〈黑日〉裡的圈，此刻疊在門上。"
    return PlayBeat("旁白", text, ch)


def _ending(p: PlayState) -> PlayBeat:
    parts = ["實驗到這裡停。右邊的軸是你走出來的痕跡，不是任務清單。"]
    if p.thief_trust and p.lockdown:
        parts.append("你放過的那個人，後來替你開了一條本來不存在的路。")
    if p.thief_turned and p.lockdown:
        parts.append("你交給守衛的那個人，沒有再出現。住宅的正門也沒有縫。")
    if p.royal:
        parts.append("事件死了。符號沒死。")
    if p.black_sun:
        parts.append("〈黑日〉沒有關。也不該關。")
    if p.daughter_trust:
        parts.append("鈴還活在你記得的語氣裡。")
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
