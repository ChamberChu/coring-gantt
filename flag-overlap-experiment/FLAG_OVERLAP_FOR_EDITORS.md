# 〈鐘樓下的失蹤者〉給改稿 AI

倉庫：https://github.com/ChamberChu/coring-gantt  
這是 **CORING 虛擬舞台裡的獨立實驗用例**，不是序章、不是正式旗標引擎。

請只改中文文本。不要改旗標 id、選項 id、`goto`、`sets`。

## 要改的檔

1. `flag_overlap_play.py` — 主劇本。每個 `_函式` 是一場：`PlayBeat(說話者, "對白", 選項 label)`。
2. `flag_overlap_demo.py` — 右邊時間軸對照句 `LINES`、切割說明 `DemoCut.note`、旗標顯示名 `FLAGS.label`。

## 不要改

- `PlayChoice` 的 `id` / `goto` / `sets`
- `PlayState` 欄位名
- 任何 `exp.bt.*` 字串
- `modes/flag_overlap_lab.py`（只有排版）
- 序章、`prologue_script.py`、其他 CORING 文本

## 改稿目標

現有對白難讀、像說明文。請改成清楚、好唸、選擇句像玩家會按的話。  
放過小孩／交給守衛、戒嚴前後守衛、有沒有看過紋章——這些分支語意要留著。
