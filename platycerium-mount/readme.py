"""README.md を gen.py の寸法と、designs/ の実際の体積と、スライスの結果から書く (build.sh が呼ぶ)。"""
import json, math, os, subprocess, sys
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, R_arc, R_top, pin_angles, rivets, snap_points, FRAMES, PRINT_GROUPS, SNAP_TEST_HOLES

RAW = "https://raw.githubusercontent.com/toshi17/print-lab/main/platycerium-mount/designs/mount.sc"

def volumes():
    out = subprocess.run(["solidcraft-cli", "eval", "designs/mount.sc", "--quiet", "--json-out", "/dev/stdout"],
                         capture_output=True, text=True, check=True)
    return {b["name"]: (b["volume_mm3"] / 1000, b["bbox"]) for b in json.loads(out.stdout)["bodies"]}

def size(bb):
    lo, hi = bb["min"], bb["max"]
    return " × ".join(f"{hi[i] - lo[i]:.0f}" for i in range(3))

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    p = P
    vol = volumes()
    sr = json.load(open("print/slice_result.json")) if os.path.exists("print/slice_result.json") else {"parts": {}}
    nsnap = len(snap_points(p)); ns = nsnap + p["snap_spare"]
    snap_len = vol["Snap"][1]["max"][2] - vol["Snap"][1]["min"][2]
    holes = "、".join(f"φ{d:g}" for d in SNAP_TEST_HOLES)
    frame_names = {"Frame_Top": "上", "Frame_L": "左", "Frame_R": "右", "Frame_LL": "左下", "Frame_LR": "右下", "Frame_B": "下の先"}
    group = lambda g: "、".join(frame_names[n] for row in PRINT_GROUPS[g] for n in row)
    parts = [
        ("plate_tr", "板 右上", size(vol["Plate_TR"][1]), vol["Plate_TR"][0], "表を下"),
        ("plate_tl", "板 左上", size(vol["Plate_TL"][1]), vol["Plate_TL"][0], "表を下"),
        ("plate_br", "板 右下", size(vol["Plate_BR"][1]), vol["Plate_BR"][0], "表を下"),
        ("plate_bl", "板 左下", size(vol["Plate_BL"][1]), vol["Plate_BL"][0], "表を下"),
        ("cross", "十字の連結板", size(vol["Cross"][1]), vol["Cross"][0], "板側を下"),
        ("hanger", "吊り輪", size(vol["Hanger"][1]), vol["Hanger"][0], "壁側を下"),
        ("frame_a", f"表の枠 ({group('frame_a')})", "", sum(vol[n][0] for row in PRINT_GROUPS["frame_a"] for n in row), "飾りを上"),
        ("frame_b", f"表の枠 ({group('frame_b')})", "", sum(vol[n][0] for row in PRINT_GROUPS["frame_b"] for n in row), "飾りを上"),
        ("pins", f"ピン {p['pin_count']} 本 + ダボ 8 本 + スナップ {ns} 本", f"φ{p['pin_head']:g} × {p['pin_len']:g}、φ{p['dowel_d']:g} × {2*p['dowel_depth'] - 1:g}、φ{2*p['rivet_a']:g} × {snap_len:.0f}",
         vol["Pin"][0]*p["pin_count"] + vol["Dowel"][0]*8 + vol["Snap"][0]*ns, "立てる (ブリム付き)"),
        ("snap_test", f"スナップの試し片 2 枚 + スナップ {len(SNAP_TEST_HOLES)} 本", "",
         vol["SnapTestBoard"][0] + vol["SnapTestFrame"][0] + vol["Snap"][0]*len(SNAP_TEST_HOLES), "片は平置き (皿を上)、スナップは立てる (ブリム付き)"),
    ]
    rows, total_m, total_g = [], 0, 0
    total_parts = [k for k, *_ in parts if k != "snap_test"]
    for k, name, sz, v, pose in parts:
        s = sr["parts"].get(k)
        tm = f"{s['minutes']//60} 時間 {s['minutes']%60} 分" if s else "-"
        gr = f"{s['grams']} g" if s else "-"
        if s and k in total_parts:
            total_m += s["minutes"]; total_g += s["grams"]
        rows.append(f"| `{k}` | {name} | {sz + ' mm' if sz else '-'} | {v:.1f} cm³ | {pose} | {tm} | {gr} |")
    proc = sr.get("process_overrides", {})
    settings = f"{sr.get('process', '-')}、{sr.get('filament', '-')}" + (
        f"、壁 {proc['wall_loops']} 周、充填 {proc['sparse_infill_density']}" if "wall_loops" in proc else "") + (
        f"、{proc['curr_bed_type']}" if "curr_bed_type" in proc else "")
    step = 90 / (p["pin_count"] // 4)
    tip = 180 - 2*math.degrees(math.atan((R_arc(p) - p["W"]/2) / (p["H"] - p["Ls"])))
    frame_h = p["frame_t"] + p["ridge_t"] + p["rivet_h"]
    txt = f"""# ビカクシダの着生板 (ゴシックの盾)

ビカクシダを壁に掛けて育てる、ゴシックの盾の形の着生板。表の真ん中の楕円に水苔を載せ、まわりのピンにテグスを交差させて掛けて押さえる。
外周に鋲を打った枠を重ね、上辺に沿ってシダの葉、下にクローバーを彫ってある。
A1 mini に収まるよう板は 4 枚、枠は 6 本に分けて刷る。屋外や水やりで濡れるので PETG で刷る (日なたに出すなら ASA)。

![全体](images/overview.png)

左から: 表 (水苔を載せる側)、裏 (壁側。リブ、十字の連結板、キーホール)、斜めから見た表。

**ブラウザで見る (SolidCraft Web)**: [全体](https://solidcraft.io/app/?open={quote(RAW, safe="")})

## 形

| 項目 | 値 | パラメータ (`gen.py`) |
|---|---|---|
| 外形 | 幅 {p['W']:g} × 高さ {p['H']:g} mm | `W`, `H` |
| 上辺 | 半径 {R_top(p):.0f} mm の凹んだ弧 2 つ (深さ {p['top_dip']:g} mm)。両端と真ん中が尖る | `top_dip` |
| 側辺 | 上の角から {p['Ls']:g} mm まっすぐ、そこから半径 {R_arc(p):.0f} mm の弧で下の尖り (約 {tip:.0f}°) へ | `Ls` |
| 表の枠 | 幅 {p['frame_w']:g} mm、厚さ {p['frame_t']:g} mm の上に、外周から {p['ridge_in']:g}〜{p['ridge_out']:g} mm の盛り上がり ({p['ridge_t']:g} mm) と鋲 {len(rivets(p))} 個 (φ{2*p['rivet_a']:g}、高さ {p['rivet_h']:g} mm)。全体の高さ {frame_h:g} mm | `frame_*`, `ridge_*`, `rivet_*` |
| 彫り込み | 上辺に沿ったシダの葉 2 本と丸、下のクローバー。深さ {p['engrave']:g} mm | `engrave`, `frond_*` |
| 板厚 / 裏のリブ | {p['T']:g} mm / 高さ {p['rib_h']:g} mm、幅 {p['rib_w']:g} mm (壁から {p['T'] + p['rib_h']:g} mm 浮く) | `T`, `rib_h`, `rib_w` |
| 水苔の楕円 | {2*p['ell_a']:g} × {2*p['ell_b']:g} mm に六角穴 (対辺 {p['hex_af']:g}、壁 {p['hex_web']:g}) | `ell_a`, `ell_b`, `hex_af`, `hex_web` |
| ピン | {2*p['pin_a']:g} × {2*p['pin_b']:g} mm の楕円上に {p['pin_count']} 本 ({step:g}° おき、つなぎ目から半分ずらす)。穴 φ{p['pin_hole']:g} × 深さ {p['pin_depth']:g} | `pin_a`, `pin_b`, `pin_count`, `pin_hole` |
| 水抜き | 枠の内側の一番下に φ{p['drain_d']:g} を 2 つ (下の 2 枚に 1 つずつ) | `drain_x`, `drain_y`, `drain_d` |
| 吊り輪 | 上辺の真ん中の尖りの上に、内径 φ{p['hang_ring_d']:g}、太さ {p['hang_ring_w']:g} mm の壁と平行な輪 | `hang_*` |
| キーホール | 裏の上の台座 2 つに、入口 φ{p['key_head']:g}、首の幅 {p['key_neck']:g}、上へ {p['key_slot']:g} mm | `key_*` |

ピンは軸 φ{p['pin_d']:g} を板の穴に差し、45° の傘 (φ{p['pin_head']:g}) の下にテグスを掛ける。折れても差し替えられ、株の形に合わせて差す穴を選べる。

<img src="images/pin.png" width="280">

左から、枠を留めるスナップ、テグス用のピン、板をつなぐダボ。

## 組み方

1. 4 枚の板の突き合わせ面のダボ穴 (φ{p['dowel_hole']:g} × 深さ {p['dowel_depth']:g}、1 辺に 2 つ) にダボを差して並べる。
2. 裏の十字の連結板をつなぎ目に当て、表から M3 × 16 の皿ボルト (ISO 10642) を 8 本通す。各板に 2 本ずつ、つなぎ目から {p['arm_w']/4:g} mm。
3. 連結板の壁側の六角の凹みに M3 ナットを入れて締める。ボルトの長さは板 {p['T']:g} + 連結板 {p['arm_t']:g} = 16 mm でちょうど合う。
4. 表の枠 6 本を、外周を板の縁にそろえて置き、スナップ {nsnap} 本 (枠 1 本に 2 本) を表から押し込む。返しが板の裏で開いて止まる。
   外すときは、裏から返しの割れ目をつまんで押し戻す。枠は板のつなぎ目をまたぐ位置で分けてあるので、つなぎ目の補強にもなる。
5. 吊り輪の下の端を、連結板の上の端に重ねる (どちらも厚さの半分が欠いてあり、重ねると連結板と同じ厚さになる)。
   表から M3 × 16 の皿ボルトを 2 本 (つなぎ目から {p['arm_w']/4:g} mm、高さ {p['hang_bolt_y']:g} mm) 通し、吊り輪の壁側の六角の凹みのナットで締める。
6. 壁のフックや釘に吊り輪を掛ける。輪の裏の面はリブと同じ高さなので、盾は傾かずに壁にもたれる。
   吊り輪を使わないときは、壁のネジ 2 本 (左右 {2*p['key_x']:g} mm 間隔) にキーホールを掛け、{p['key_slot']:g} mm 下げる。
   使えるネジは頭 φ{p['key_head'] - 0.5:g} 以下、頭の厚さ {p['rib_h'] - p['key_floor'] - p['key_neck_t']:g} mm 以下、首が壁から {p['key_neck_t']:g} mm 以上出ているもの。

## スナップ

枠は接着せず、鋲のうち {nsnap} 個を押し込み式のピン (スナップ) にして留める。頭は飾りの鋲と同じ形 (φ{2*p['rivet_a']:g}) で、
下の 45° の円錐が枠の皿に座る。軸 φ{p['snap_shaft']:g} は枠と板の穴 φ{p['snap_hole']:g} を通り、先の返しが板の裏で
穴の縁に {p['snap_catch']:g} mm 掛かる。返しは先から {p['snap_slot_len']:g} mm の割れ目 (幅 {p['snap_slot']:g} mm) で閉じて穴を通る。
位置は、枠の部品ごとにいちばん離れた 2 つの鋲のうち、裏のリブ、つなぎ目、キーホールの台座に返しが当たらないもの。

はめあいはプリンタで変わるので、先に `snap_test` を刷って確かめる。
板と同じ厚さ ({p['T']:g} mm) の片と、枠と同じ厚さで皿の付いた片に、左から {holes} の穴がある (左の手前の角を落としてある)。
2 枚を重ねてスナップを押し込み、ちょうどよく止まって抜けない穴の径を `snap_hole` にする。
どの穴でも返しが掛からなければ `snap_catch` を大きく、押し込めなければ小さくする。

## 設計の決めごと

- 板厚 {p['T']:g} mm に表の皿穴と裏のナットの凹みは両方入らないので、ナットは連結板の壁側に入れる。
- 連結板の腕の幅は {p['arm_w']:g} mm。ボルトをつなぎ目から {p['arm_w']/4:g} mm に置き、皿穴の縁とつなぎ目の間を残す。
- 六角穴は、つなぎ目から {p['arm_w']/2:g} mm (腕の幅の半分) 以内には開けない。連結板の腕でふさがるため。
- 裏の格子のリブは楕円の外だけ。楕円の中を通すと六角穴をふさぐ。楕円のまわりは輪のリブで囲む。
- 板は表を下にして刷るので、表の飾りのうち盛り上げるもの (枠と鋲) は別部品にし、飾りを上にして刷る。図柄は板の表に彫り込む。
- 枠に板へ伸びる爪を付けると、飾りを上にして刷ったときに宙に浮くので、別部品のスナップで留める。スナップは返しを下にして立てて刷り、どこも 45° より寝た面がない。
- 吊り輪は十字の連結板に留めるので、重さは 4 枚の板に分かれてかかる。板の裏の、吊り輪が通るところのリブは削ってある。
  連結板と吊り輪は重ねたところでどちらも半分の厚さにして、ボルトの長さを本体と同じ 16 mm にそろえた。
- 外形の大きさは変えず、枠と図柄の分だけ水苔の楕円を小さくした ({2*p['ell_a']:g} × {2*p['ell_b']:g} mm)。楕円の中心はつなぎ目の交点に置き、ピンがつなぎ目から 6 mm 以上離れるよう {p['pin_count']} 本にした。
- `gen.py` は、ピンがつなぎ目、枠、皿穴に近すぎるとき、図柄が枠やピンにかかるとき、水抜きが枠の下に入るとき、キーホールの台座が外形からはみ出すときに止まる。

## 印刷

`print/` の 3MF は、刷る向きにしてベッドの真ん中に置いてある。`print/sliced/` は Bambu Studio でスライス済みの 3MF
({settings}、サポートなし)。板は 1 枚ずつ、枠は 3 本ずつ、ピンとダボとスナップは 1 枚にまとめて刷る。

| 部品 | 中身 | 大きさ | 体積 (中まで埋めた場合) | 向き | 印刷時間 | フィラメント |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

合計 {total_m//60} 時間 {total_m%60} 分、{total_g:.0f} g (試し片を除く)。ほかに M3 × 16 の皿ボルトとナットが 10 組 (板と連結板に 8 組、吊り輪に 2 組) 要る。
スナップ ({ns} 本、予備 {p['snap_spare']} 本を含む) は細く背が高いので、ピンの板と試し片はブリムを付けて刷る。

まだ実物で印刷していない。ピンと穴、ダボと穴のはめあいは、1 組刷ってから `pin_hole`、`dowel_hole` で合わせる。
彫り込みのシダの小葉は幅 1.2〜2 mm なので、刷って細かさが足りなければ `frond_slots` の幅を広げる。

## 作り直しと確認

```sh
./build.sh   # python3、solidcraft-cli、(あれば) bambu-studio
```

- `gen.py` が `scripts/mount.json` (全体) を書き、組んだ部品の外形から `scripts/<部品>_print.json` (刷る向きにして 3MF を書き出す) を書く。
- `solidcraft-cli eval designs/mount.sc` で部品ごとの体積を確かめる。
"""
    open("README.md", "w").write(txt)

if __name__ == "__main__":
    main()
