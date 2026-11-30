"""README.md を gen.py の寸法と、designs/ の実際の体積から書く (build.sh が呼ぶ)。"""
import json, os, subprocess, sys
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, link_hp, hanger_geom, tab_top, pin_front, sole_gap, sole_back, bar_front

RAW = "https://raw.githubusercontent.com/toshi17/print-lab/main/slipper-rack/designs"
FLOOR = 600.0   # 洗面台の取っ手の上端から床まで (測った値)
PLA = 1.24      # g/cm3

def app(k): return "https://solidcraft.io/app/?open=" + quote(f"{RAW}/{k}.sc", safe="")

def volume(k):
    out = subprocess.run(["solidcraft-cli", "eval", f"designs/{k}.sc"], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)["total"]["volume_mm3"] / 1000

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    p = P
    lh, pitch = link_hp(p)
    vol = {k: volume(k) for k in ("hanger", "rack", "link")}
    h = {"hanger": hanger_geom(p)[2], "rack": p["rack_hp"] + tab_top(p), "link": lh + tab_top(p)}
    first = p["bar_h"] + p["first_clear"]                     # 取っ手の上端から 1 段目の爪の先
    bottom = lambda n: first + (n - 1) * pitch - p["toe_up"] + p["slipper_len"]
    fits = max(n for n in range(1, 10) if n == 1 or bottom(n) <= FLOOR - 20)
    row = lambda k, name, role: (f"| <img src=\"images/{k}.png\" width=\"160\"> | `{k}` {name} | {h[k]:.1f} mm | "
                                 f"{vol[k]:.1f} cm³ (約 {vol[k]*PLA:.0f} g) | {role} |")
    cm = lambda mm: f"{mm/10:.1f} cm"
    import strength
    srows, sF = strength.rows()
    strength_table = "\n".join(f"| {n} | {s:.1f} MPa | {st:.1f} MPa | {st/s:.1f} 倍 |" for n, s, st, note in srows)
    sr = json.load(open("print/slice_result.json")) if os.path.exists("print/slice_result.json") else {"parts": {}}
    pose = {"hanger": "横に寝かせる", "rack": "横に寝かせる" if p["rack_build"] == "X" else "立てる", "link": "立てる"}
    lines = ["| 部品 | 向き | サポート | 印刷時間 | フィラメント |", "|---|---|---|---|---|"]
    for k in ("hanger", "rack", "link"):
        v = sr["parts"].get(k)
        sup = "ツリー (自動)" if v and v["support"] else "なし"
        tm = f"{v['minutes']//60} 時間 {v['minutes']%60} 分" if v else "-"
        gr = f"{v['grams']} g" + (f" (サポート {v['support_grams']} g)" if v and v["support_grams"] else "") if v else "-"
        lines.append(f"| `{k}` | {pose[k]} | {sup} | {tm} | {gr} |")
    print_table = "\n".join(lines)
    text = f"""# スリッパラック

洗面台の扉の取っ手 (上から見るとコの字の棒) に掛けて、スリッパを左右並べて 1 足ずつ掛ける。
ラックと繋ぎを交互につないで縦に増やせる (取っ手の下に十分な高さがあるとき)。26cm の冬用スリッパを想定。

![全体](images/overview.png)

左: 取っ手 (ベージュ、仮の形) にフック、ラック、繋ぎ、ラックを掛け、両方の段にスリッパの代わりの形 (オレンジ) を掛けた様子。右: 横から見たところ。

**ブラウザで見る (SolidCraft Web)**:
[全体]({app('assembly')}) ·
[取っ手用フック]({app('hanger')}) ·
[ラック]({app('rack')}) ·
[繋ぎ]({app('link')})

## 部品

| | 部品 | 高さ | 体積 (PLA で中まで埋めた場合) | 役割 |
|---|---|---|---|---|
{row('hanger', '取っ手用フック', '取っ手の棒に上から掛け、下のピンでラックを吊る')}
{row('rack', 'ラック', 'スリッパ 1 足を掛ける')}
{row('link', '繋ぎ', 'ラックの間を空ける (2 足目から)')}

組み方: `hanger` → `rack` → `link` → `rack` → `link` → `rack` …

## 掛け方

1. 背板と U 字フックの間 ({sole_gap(p):.0f} mm) に、スリッパをかかとから上から差し込む。
2. U の 2 本の爪がそれぞれの甲の内側に入り、甲の内側の側面が爪と真ん中の円板の間 ({p['clamp_gap']:.0f} mm) に挟まる。
3. つま先の奥が爪の先に乗って止まる。足裏は扉側、甲が手前を向く。掛けたスリッパは扉から約 {cm(sole_back(p) + p['sole_t'] + 40)} 手前まで出る。

甲を爪にかぶせ終わるまでは、足裏が背板と U の間にあってスリッパを傾けられない。
そのため、爪の先の上に、つま先から甲の入り口までの長さ ({cm(p['toe_box'])}) と余裕の空きが要る。
1 段目では、取っ手の棒 (扉から {cm(bar_front(p))}) の前に足裏が来るように U を前に出してあるので、
棒は通り道にかからない。フックは取っ手の棒の下端から 1 段目の爪の先までを {cm(p['first_clear'])} 空けている。
2 段目より下は上のラックの U が通り道にかかるので、爪の先から上のラックの U の底まで {cm(p['insert_clear'])} 以上空けている。

上下のスリッパは重ねられない。上の段の足裏は U の後ろで押さえられていて、下の段の甲の前に逃げられないため。
そのためラックの間隔は、上のスリッパの下端と下のスリッパの上端の間に {cm(p['stack_margin'])} 空くように {cm(pitch)} にしている
(これで下の爪の先の上にも、掛けるための空きがある)。2 足以上掛けるときは、下の段から掛ける。

連結: 下の部品のタブのキーホール (大きい穴) に上の部品のピン 2 本を通し、{p['drop']:.0f} mm 下げて掛ける。

## 取っ手からの位置 (取っ手の上端から下へ)

| | 1 足 | 2 足 |
|---|---|---|
| 1 段目の爪の先 | {cm(first)} | {cm(first)} |
| 2 段目の爪の先 | | {cm(first + pitch)} |
| 一番下のスリッパの下端 | {cm(bottom(1))} | {cm(bottom(2))} |

洗面台の扉 (取っ手の上端から床まで約 {cm(FLOOR)}) では {fits} 足まで。2 足だと一番下のスリッパが取っ手の上端から {cm(bottom(2))} まで下がる。
別の扉の取っ手にも同じ部品を掛けられる。

## 寸法の前提

| 項目 | 値 | パラメータ (`gen.py`) |
|---|---|---|
| 取っ手の棒と扉の隙間 | {p['bar_gap']:.0f} mm (写真から読み取り) | `bar_gap` |
| 棒の太さ (手前から奥) | {p['bar_d']:.0f} mm (写真から読み取り) | `bar_d` |
| 棒の高さ (上下) | {p['bar_h']:.0f} mm (測った値) | `bar_h` |
| つま先から甲の入り口まで | {p['toe_box']:.0f} mm (冬用スリッパで測った値) | `toe_box` |
| 取っ手の棒の下端から 1 段目の爪の先まで | {p['first_clear']:.0f} mm | `first_clear` |
| 2 段目より下: 爪の先から上のラックの U の底まで | {p['insert_clear']:.0f} mm 以上 | `insert_clear` |
| スリッパの長さ / 上下のスリッパの間 | {p['slipper_len']:.0f} mm / {p['stack_margin']:.0f} mm | `slipper_len`, `stack_margin` |
| スリッパの底の厚さ | {p['sole_t']:.0f} mm (冬用で測った値) | `sole_t` |
| スリッパの底が通る隙間 | {sole_gap(p):.0f} mm (取っ手の棒の前 (扉から {sole_back(p):.1f} mm) に、底と余裕 {p['sole_margin']:.0f} mm) | `sole_t`, `sole_margin` |
| 甲の側面を挟む隙間 | {p['clamp_gap']:.0f} mm (冬用の厚いスリッパ向け) | `clamp_gap` |

## 印刷

`print/` の 3MF は、刷る向きにしてベッドの真ん中に置いてある。`print/sliced/` は Bambu Studio でスライス済みの 3MF
(A1 mini 0.4 mm ノズル、0.20mm Standard、Bambu PLA Basic、壁 2 周、インフィル 15%) で、そのまま開いてプリンタに送れる。

{print_table}

まだ実物で印刷していない。挟む隙間と、取っ手のフックのはまり具合は 1 つ刷ってから合わせる。

## 強さの見積もり

冬用スリッパ 1 足 {strength.SLIPPER_KG:.1f} kg の {strength.LOAD_FACTOR:.0f} 倍 ({sF:.0f} N) と、爪の先を横から {strength.PUSH_N:.0f} N で押したときの、弱いところの応力 (`strength.py`、手計算)。
PLA の強さは、層に沿う向き {strength.PLA_IN_LAYER:.0f} MPa、層をはがす向き {strength.PLA_ACROSS:.0f} MPa の半分 (壁とインフィルの分) とみている。
ラックを横に寝かせて刷るのは、爪と背板の曲げを層に沿う向きにするため (立てて刷ると爪は 0.3 倍で折れる)。

| 場所 | 応力 | 強さ (実効) | 余裕 |
|---|---|---|---|
{strength_table}

## 作り直しと確認

```sh
./build.sh          # gen.py の P を変えたら、designs/、print/ (スライス済みも)、画像、README を作り直す
python3 check.py    # 組んだ状態、連結の途中、スリッパを掛ける途中、全段に掛けた状態に当たりがないか
python3 strength.py # 弱いところの応力と余裕
```

`check.py` はスリッパの代わりの形 (底、甲、つま先) を各段に置き、掛けた位置から甲の入り口が爪の先に来る高さまで持ち上げて、
部品と取っ手 (棒と脚) に当たらないことを SolidCraft の干渉チェックで確かめる。
"""
    open("README.md", "w").write(text)

if __name__ == "__main__":
    main()
