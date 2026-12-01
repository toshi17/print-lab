"""README.md を gen.py の寸法と、designs/ の実際の体積と、スライスの結果から書く (build.sh が呼ぶ)。"""
import json, os, subprocess, sys
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, R_arc, pin_angles

RAW = "https://raw.githubusercontent.com/toshi17/print-lab/main/platycerium-mount/designs/mount.sc"
PETG = 1.27   # g/cm3

def volumes():
    out = subprocess.run(["solidcraft-cli", "eval", "designs/mount.sc", "--quiet", "--json-out", "/dev/stdout"],
                         capture_output=True, text=True, check=True)
    return {b["name"]: b["volume_mm3"] / 1000 for b in json.loads(out.stdout)["bodies"]}

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    p = P
    vol = volumes()
    sr = json.load(open("print/slice_result.json")) if os.path.exists("print/slice_result.json") else {"parts": {}}
    hw, bot = p["W"]/2, p["H"] - p["Ytop"]
    th = p["T"] + p["rib_h"]
    parts = [
        ("plate_tr", "板 右上", f"{hw:g} × {p['Ytop']:g} × {th:g}", vol["Plate_TR"], "表を下"),
        ("plate_tl", "板 左上", f"{hw:g} × {p['Ytop']:g} × {th:g}", vol["Plate_TL"], "表を下"),
        ("plate_br", "板 右下", f"{hw:g} × {bot:g} × {th:g}", vol["Plate_BR"], "表を下"),
        ("plate_bl", "板 左下", f"{hw:g} × {bot:g} × {th:g}", vol["Plate_BL"], "表を下"),
        ("cross", "十字の連結板", f"{p['arm_len']:g} × {p['arm_len']:g} × {p['arm_t']:g}", vol["Cross"], "板側を下"),
        ("pins", f"ピン {p['pin_count']} 本 + ダボ 8 本", f"φ{p['pin_head']:g} × {p['pin_len']:g}、φ{p['dowel_d']:g} × {2*p['dowel_depth'] - 1:g}",
         vol["Pin"]*p["pin_count"] + vol["Dowel"]*8, "立てる"),
    ]
    rows, total_m, total_g = [], 0, 0
    for k, name, size, v, pose in parts:
        s = sr["parts"].get(k)
        tm = f"{s['minutes']//60} 時間 {s['minutes']%60} 分" if s else "-"
        gr = f"{s['grams']} g" if s else "-"
        if s:
            total_m += s["minutes"]; total_g += s["grams"]
        rows.append(f"| `{k}` | {name} | {size} mm | {v:.1f} cm³ | {pose} | {tm} | {gr} |")
    proc = sr.get("process_overrides", {})
    settings = f"{sr.get('process', '-')}、{sr.get('filament', '-')}" + (
        f"、壁 {proc['wall_loops']} 周、充填 {proc['sparse_infill_density']}" if "wall_loops" in proc else "") + (
        f"、{proc['curr_bed_type']}" if "curr_bed_type" in proc else "")
    step = 90 / (p["pin_count"] // 4)
    txt = f"""# ビカクシダの着生板 (盾形)

ビカクシダを壁に掛けて育てる、盾の形の着生板。表の真ん中の楕円に水苔を載せ、まわりのピンにテグスを交差させて掛けて押さえる。
A1 mini に収まるよう 4 枚に分けて刷り、裏の十字の連結板でつなぐ。屋外や水やりで濡れるので PETG で刷る (日なたに出すなら ASA)。

![全体](images/overview.png)

左から: 表 (水苔を載せる側)、裏 (壁側。リブ、十字の連結板、キーホール)、斜めから見た裏。

**ブラウザで見る (SolidCraft Web)**: [全体](https://solidcraft.io/app/?open={quote(RAW, safe="")})

## 形

| 項目 | 値 | パラメータ (`gen.py`) |
|---|---|---|
| 外形 | 幅 {p['W']:g} × 高さ {p['H']:g} mm、上の角 R{p['Rc']:g} | `W`, `H`, `Rc` |
| 側辺 | 上から {p['Ls']:g} mm まっすぐ、そこから半径 {R_arc(p):.1f} mm の弧で下端へ | `Ls` |
| 板厚 / 裏のリブ | {p['T']:g} mm / 高さ {p['rib_h']:g} mm、幅 {p['rib_w']:g} mm (壁から {p['T'] + p['rib_h']:g} mm 浮く) | `T`, `rib_h`, `rib_w` |
| 水苔の楕円 | {2*p['ell_a']:g} × {2*p['ell_b']:g} mm に六角穴 (対辺 {p['hex_af']:g}、壁 {p['hex_web']:g}) | `ell_a`, `ell_b`, `hex_af`, `hex_web` |
| ピン | {2*p['pin_a']:g} × {2*p['pin_b']:g} mm の楕円上に {p['pin_count']} 本 ({step:g}° おき、つなぎ目から半分ずらす)。穴 φ{p['pin_hole']:g} × 深さ {p['pin_depth']:g} | `pin_a`, `pin_b`, `pin_count`, `pin_hole` |
| 水抜き | 下端の近くに φ{p['drain_d']:g} を 4 つ (下の 2 枚に 2 つずつ) | `drain_x`, `drain_y`, `drain_d` |
| キーホール | 裏の上の台座 2 つに、入口 φ{p['key_head']:g}、首の幅 {p['key_neck']:g}、上へ {p['key_slot']:g} mm | `key_*` |

ピンは軸 φ{p['pin_d']:g} を板の穴に差し、45° の傘 (φ{p['pin_head']:g}) の下にテグスを掛ける。折れても差し替えられ、株の形に合わせて差す穴を選べる。

<img src="images/pin.png" width="240">

## 組み方

1. 4 枚の板の突き合わせ面のダボ穴 (φ{p['dowel_hole']:g} × 深さ {p['dowel_depth']:g}、1 辺に 2 つ) にダボを差して並べる。
2. 裏の十字の連結板をつなぎ目に当て、表から M3 × 16 の皿ボルト (ISO 10642) を 8 本通す。各板に 2 本ずつ、つなぎ目から {p['arm_w']/4:g} mm。
3. 連結板の壁側の六角の凹みに M3 ナットを入れて締める。ボルトの長さは板 {p['T']:g} + 連結板 {p['arm_t']:g} = 16 mm でちょうど合う。
4. 壁のネジ 2 本 (左右 {2*p['key_x']:g} mm 間隔) にキーホールを掛け、{p['key_slot']:g} mm 下げる。
   使えるネジは頭 φ{p['key_head'] - 0.5:g} 以下、頭の厚さ {p['rib_h'] - p['key_floor'] - p['key_neck_t']:g} mm 以下、首が壁から {p['key_neck_t']:g} mm 以上出ているもの。

## 設計の決めごと

- 板厚 {p['T']:g} mm に表の皿穴と裏のナットの凹みは両方入らないので、ナットは連結板の壁側に入れる。
- 連結板の腕の幅は {p['arm_w']:g} mm。ボルトをつなぎ目から {p['arm_w']/4:g} mm に置き、皿穴の縁とつなぎ目の間を残す。
- 六角穴は、つなぎ目から {p['arm_w']/2:g} mm (腕の幅の半分) 以内には開けない。連結板の腕でふさがるため。
- 裏の格子のリブは楕円の外だけ。楕円の中を通すと六角穴をふさぐ。楕円のまわりは輪のリブで囲む。
- 側辺に接する弧でつなぐので、下端は約 {180 - 2*__import__('math').degrees(__import__('math').atan((R_arc(p) - p['W']/2) / (p['H'] - p['Ls']))):.0f}° の鈍い角になり、ほぼ丸く見える。尖らせたいときは `Ls` を短くする。

## 印刷

`print/` の 3MF は、刷る向きにしてベッドの真ん中に置いてある。`print/sliced/` は Bambu Studio でスライス済みの 3MF
({settings}、サポートなし)。板は 1 枚ずつ、ピンとダボは 1 枚にまとめて刷る。

| 部品 | 中身 | 大きさ | 体積 (中まで埋めた場合) | 向き | 印刷時間 | フィラメント |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

合計 {total_m//60} 時間 {total_m%60} 分、{total_g:.0f} g。ほかに M3 × 16 の皿ボルトとナットが 8 組要る。

まだ実物で印刷していない。ピンと穴、ダボと穴のはめあいは、1 組刷ってから `pin_hole`、`dowel_hole` で合わせる。

## 作り直しと確認

```sh
./build.sh   # python3、solidcraft-cli、(あれば) bambu-studio
```

- `gen.py` が `scripts/mount.json` (全体) と `scripts/<部品>_print.json` (刷る向きにして 3MF を書き出す) を書く。
  部品の大きさ ({hw:g} × {p['Ytop']:g}、{hw:g} × {bot:g}、{p['arm_len']:g} × {p['arm_len']:g}) が 175 mm を超えるときと、ピン穴がつなぎ目や六角穴に近すぎるときは止まる。
- `solidcraft-cli eval designs/mount.sc` で部品ごとの体積を確かめる。
"""
    open("README.md", "w").write(txt)

if __name__ == "__main__":
    main()
