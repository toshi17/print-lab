"""README.md を gen.py の寸法と、designs/ の実際の体積から書く (build.sh が呼ぶ)。"""
import json, os, subprocess, sys
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, LIFT_CLIP_PLAY, LIFT_CLIP_TOP_CLEAR, SPACER_KEY_PLAY, SPACER_KEY_CLEAR, RACK_TILTED, RACK_TILTED_10, TIP_CAP_OVERHANG, TIP_CAP_DEPTH, TIP_CAP_CLEARANCE, link_hp, link_plate_height, hanger_geom, tab_top, pin_front, sole_gap, sole_back, bar_front, first_prong, spacer_window

RAW = "https://raw.githubusercontent.com/toshi17/print-lab/main/slipper-rack/designs"
PAIRS = 2       # 掛ける段の数 (バーの下は床まで十分に空いている)
PLA = 1.24      # g/cm3

def app(k): return "https://solidcraft.io/app/?open=" + quote(f"{RAW}/{k}.sc", safe="")

def volume(k):
    out = subprocess.run(["solidcraft-cli", "eval", f"designs/{k}.sc"], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)["total"]["volume_mm3"] / 1000

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    p = P
    lh, pitch = link_hp(p)
    vol = {k: volume(k) for k in ("hanger", "spacer", "rack", "link", "link_short", "rack_tilted", "rack_tilted_10")}
    hg = hanger_geom(p)
    h = {"hanger": hg["top"], "spacer": hg["s1"] - hg["s0"], "rack": p["rack_hp"] + tab_top(p), "link": lh + tab_top(p), "link_short": link_plate_height("link_short", p) + tab_top(p), "rack_tilted": p["rack_hp"] + tab_top(p), "rack_tilted_10": p["rack_hp"] + tab_top(p)}
    first = p["bar_h"] + first_prong(p)                       # 下のバーの上端から 1 段目の爪の先
    bottom = lambda n: first + (n - 1) * pitch - p["toe_up"] + p["slipper_len"]
    row = lambda k, name, role: (f"| <img src=\"images/{k}.png\" width=\"160\"> | `{k}` {name} | {h[k]:.1f} mm | "
                                 f"{vol[k]:.1f} cm³ (約 {vol[k]*PLA:.0f} g) | {role} |")
    cm = lambda mm: f"{mm/10:.1f} cm"
    import strength
    srows, sF = strength.rows()
    strength_table = "\n".join(f"| {n} | {s:.1f} MPa | {st:.1f} MPa | {st/s:.1f} 倍 |" for n, s, st, note in srows)
    sr = json.load(open("print/slice_result.json")) if os.path.exists("print/slice_result.json") else {"parts": {}}
    pose = {"hanger": "横に寝かせる", "spacer": "溝のふたを下にする", "rack": "横に寝かせる" if p["rack_build"] == "X" else "立てる", "link": "立てる", "link_short": "立てる", "rack_tilted": "横に寝かせる" if p["rack_build"] == "X" else "立てる"}
    pose["rack_tilted_10"] = pose["rack_tilted"]
    lines = ["| 部品 | 向き | サポート | 印刷時間 | フィラメント |", "|---|---|---|---|---|"]
    for k in ("hanger", "spacer", "rack", "link", "link_short", "rack_tilted", "rack_tilted_10"):
        v = sr["parts"].get(k)
        sup = "ツリー (自動)" if v and v["support"] else "なし"
        tm = f"{v['minutes']//60} 時間 {v['minutes']%60} 分" if v else "-"
        gr = f"{v['grams']} g" + (f" (サポート {v['support_grams']} g)" if v and v["support_grams"] else "") if v else "-"
        lines.append(f"| `{k}` | {pose[k]} | {sup} | {tm} | {gr} |")
    for k in ("tip_caps_30", "tip_caps_30_upright"):
        if caps := sr["parts"].get(k):
            lines.append(f"| `{k}` (左右一組) | 穴を上に向ける | なし | {caps['minutes']} 分 | {caps['grams']} g |")
    if clip := sr["parts"].get("lift_clip"):
        lines.append(f"| `lift_clip` (PETG) | 側面を下にする | なし | {clip['minutes']} 分 | {clip['grams']} g |")
    for k, pose_label in (("spacer_lock", "溝のふたを下にする"), ("spacer_key", "上面を下にする")):
        if part := sr["parts"].get(k):
            lines.append(f"| `{k}` | {pose_label} | なし | {part['minutes']} 分 | {part['grams']} g |")
    print_table = "\n".join(lines)
    text = f"""# スリッパラック

洗面所のタオル掛け (上下 2 本のバー) に掛けて、スリッパを左右並べて 1 足ずつ掛ける。
ラックと繋ぎを交互につないで縦に増やせる (ここでは 2 段)。26cm の冬用スリッパを想定。

![全体](images/overview.png)

左: タオル掛け (ベージュ、仮の形) にフック、繋ぎ、ラック、繋ぎ、ラックを掛け、両方の段にスリッパの代わりの形 (オレンジ) を掛けた様子。右: 横から見たところ。

**ブラウザで見る (SolidCraft Web)**:
[全体]({app('assembly')}) ·
[バー用フック]({app('hanger')}) ·
[ラック]({app('rack')}) ·
[繋ぎ]({app('link')}) ·
[短い繋ぎ]({app('link_short')}) ·
[短い繋ぎで組んだ全体]({app('assembly_short')}) ·
[傾斜爪の試作]({app('rack_tilted')}) ·
[傾斜爪の試作を組んだ全体]({app('assembly_tilted')}) ·
[傾斜爪 10°]({app('rack_tilted_10')}) ·
[傾斜爪 10°で組んだ全体]({app('assembly_tilted_10')})

## 部品

| | 部品 | 高さ | 体積 (PLA で中まで埋めた場合) | 役割 |
|---|---|---|---|---|
{row('hanger', 'バー用フック', '上のバーに掛ける。下のピンで繋ぎを吊る')}
{row('spacer', '当て', 'フックの背板のレールにはめて、下のバーの裏に入れる。ラックが前に倒れようとする力を受ける')}
{row('rack', 'ラック', 'スリッパ 1 足を掛ける')}
{row('rack_tilted', '傾斜爪の試作', 'つま先を壁側に寄せて掛ける比較用ラック')}
{row('rack_tilted_10', '傾斜爪 10°', '5°版と同じ連結部で傾きだけを増やした比較用ラック')}
{row('link', '繋ぎ', 'フックと 1 段目の間、ラックの間を空ける')}
{row('link_short', '短い繋ぎ', 'フックの直下に使い、1 段目を高くする')}

組み方: `hanger` (+ `spacer`) → `link` → `rack` → `link` → `rack` … (2 足なら link 2 つ、rack 2 つ)

1 段目を高くしたいときは、`hanger` の直下だけ `link_short` に交換する。標準より {p['short_link_reduction']:g} mm 短く、
下のバーの下端から 1 段目の爪の先までが {first_prong(p, short_top=True):.0f} mm になる。段間には標準の `link` を使い、段の間隔は {cm(pitch)} を確保する。

`rack_tilted` は U 字フックを底の内側から壁側へ {RACK_TILTED['hook_back_tilt']:g}° 傾けた試作。差し込み時に連結タブを避けるため、U 字フックだけを 2 mm 手前に寄せ、標準に比べて爪先が約 4 mm 壁側へ寄る。
標準の `rack` と入れ替えて使い、スリッパを少し壁側に傾けて差し込む。厚さ 50 mm の硬い底を模した CAD モデルでは、まっすぐ持ち上げる途中で爪への干渉が出る。掛け外しと回り込みへの効果は実物で比較する。

`rack_tilted_10` は前後位置を 5° 版に合わせ、爪を壁側へ {RACK_TILTED_10['hook_back_tilt']:g}° 傾けた比較用モデル。爪先は標準より約 10 mm、5° 版より約 6 mm 壁に近い。

### 爪先の回り止めキャップ（試作）

![左右のキャップ](images/tip_caps_30.png)

`tip_caps_30` は爪先にかぶせる左右一組のキャップ。左は左、右は右へ、爪の外縁から {TIP_CAP_OVERHANG:g} mm 張り出す。
標準、5° 版、10° 版の爪は幅 {p['rod_w']:g} mm × 厚さ {p['hook_t']:g} mm で共通。
キャップの差し込み穴は深さ {TIP_CAP_DEPTH:g} mm、横と前後のすき間は各面 {TIP_CAP_CLEARANCE:g} mm。
はめ合いのきつさと、スリッパの回転を抑える効果は実物で確認する。

[キャップ左右一組]({app('tip_caps_30')}) · [10° 版に装着した状態]({app('rack_tilted_10_caps')})

`tip_caps_30_upright` は同じ張り出し量と差し込み穴で、横腕を縦 10 mm × 前後 8 mm にした比較用モデル。横腕は元の試作より前後に 4 mm 薄く、縦に 7 mm 高い。
[縦長の横腕のキャップ]({app('tip_caps_30_upright')}) · [10° 版への装着状態]({app('rack_tilted_10_caps_upright')})

## 掛け方

1. 背板と U 字フックの間 ({sole_gap(p):.0f} mm) に、スリッパをかかとから上から差し込む。
2. U の 2 本の爪がそれぞれの甲の内側に入り、甲の内側の側面が爪と真ん中の円板の間 ({p['clamp_gap']:.0f} mm) に挟まる。
3. つま先の奥が爪の先に乗って止まる。足裏は壁側、甲が手前を向く。掛けたスリッパは壁から約 {cm(sole_back(p) + p['sole_t'] + 40)} 手前まで出る。

甲を爪にかぶせ終わるまでは、足裏が背板と U の間にあってスリッパを傾けられない。
そのため、爪の先の上に、つま先から甲の入り口までの長さ ({cm(p['toe_box'])}) と余裕の空きが要る。
1 段目は、下のバーの下端から爪の先までを {cm(first_prong(p))} 空けて、バーが通り道にかからないようにしている
(下のバーは壁から {cm(bar_front(p))} 前まで出ているので、足裏をバーの前に通すとラックが深くなる)。
2 段目より下は上のラックの U が通り道にかかるので、爪の先から上のラックの U の底まで {cm(p['insert_clear'])} 以上空けている。

上下のスリッパは重ねられない。上の段の足裏は U の後ろで押さえられていて、下の段の甲の前に逃げられないため。
そのためラックの間隔は、上のスリッパの下端と下のスリッパの上端の間に {cm(p['stack_margin'])} 空くように {cm(pitch)} にしている
(これで下の爪の先の上にも、掛けるための空きがある)。2 足以上掛けるときは、下の段から掛ける。

連結: キーホールは L 字。下の部品のタブの大きい穴に上の部品のピン 2 本を通し、{p['drop']:.0f} mm 下げてから、横に {p['slide']:.1f} mm ずらしてカチッと止める
(タブを前から見て右へ。外すときは左へ戻して持ち上げる)。横にずらした後はピンが溝の壁で上下から押さえられるので、
片側だけにスリッパを掛けても部品が回らず、ピンも抜けない。

## フックの取り付け

フックはタオル掛けの上下 2 本のバーで押さえる。

- 上のバーに上から掛けて、重さを支える。
- 下のバーの裏に当て (`spacer`、壁から {cm(p['bar_gap'] - p['spacer_clear'])} まで届く塊) が入る。スリッパは壁から前に出ているので、
  その重さでラックの上が壁から離れようとし、フックの下を手前に引く。当てが下のバーの裏に当たってそれを止める。
  レールの高さは実物の下のバーに合わせ、当てはバーの上下に各 {p['spacer_over']:g} mm ずつはみ出す。
  バーの裏には {p['spacer_clear']:g} mm の差し込み余裕を残す。
- 当ては別の部品にしている。フックの背板は上下のバーの裏を通るので、上のバーの裏の隙間 ({p['upper_gap']:.0f} mm) を通れない大きな当ては付けられない。
- 付け方:
  1. フックをタオル掛けの上から、バーの裏に沿って下ろし、上のバーに掛ける。
  2. 当てを上下のバーの間から、下のバーの上端より {spacer_window(p)[0]:.0f}〜{spacer_window(p)[1]:.0f} mm 上の高さで差し込み、壁に寄せる。
  3. 当ての溝をフックの背板のレールに上からはめて、下ろす。溝は上がふさがっていて、レールの上端に乗って止まる。
  4. 繋ぎ、ラックの順に掛ける。
- フックを上のバーまで伸ばすと、スリッパを掛ける空きをとって 175 mm を超えるので、フックと 1 段目のラックの間に繋ぎを 1 つ入れる。

### 上のバーの抜け止め（試作）

![抜け止めクリップ](images/lift_clip.png)

`lift_clip` は上段バーの前を覆う着脱式クリップ。下の爪がバーの下面に当たり、上の爪が `hanger` の天面を押さえる。
設計上は、バーに乗った位置から約 {LIFT_CLIP_PLAY + LIFT_CLIP_TOP_CLEAR:g} mm 上がると止まる。
A1 mini 用のスライス済みデータは Generic PETG を使用。クリップの保持力と着脱時のしなりは実物で確認する。

1. `hanger` と `spacer` を取り付けてから、クリップの下の爪を上段バーの下に差し込む。
2. クリップの上端を手前に引きながら持ち上げ、上の爪が `hanger` の天面を越えたら手を離す。
3. 外すときは上端を手前に引いて上の爪を外し、下へ抜く。

[抜け止めクリップのモデル]({app('lift_clip')}) · [上段バーに装着した状態]({app('hanger_with_lift_clip')})

### 下のバーの抜け止め（差し替え用）

![下段バーの抜け止めを取り付けた状態](images/spacer_lock.png)

既存の `hanger` のレールに `spacer_lock` を付け、PETG の `spacer_key` を正面から見て右側から横に差し込む。
キーの先が下段バーの下面まで届き、ラックを持ち上げるとキーがバーに当たる。バーに乗った状態からの設計上の遊びは約 {SPACER_KEY_PLAY + SPACER_KEY_CLEAR:g} mm。
キーは溝で上下と前後を押さえ、左側に出るばね爪と右側のつまみで横を止める。

1. `hanger` をバーに掛けて奥まで下ろす。キーを入れる前に、`spacer_lock` のいちばん下が下段バーの上端より約 7 mm 上に来る高さで手前から差し込み、レールに沿って下ろす。
2. 右のつまみを押し、先端のばね爪が左まで抜けるところまで横に差し込む。
3. 外すときは左のばね爪を手前に押しながら、右のつまみを引いてキーを抜く。保持力と着脱時のしなりは実物で確認する。

[溝付きの当て]({app('spacer_lock')}) · [横差しキー]({app('spacer_key')}) · [下段バーに装着した状態]({app('hanger_with_spacer_lock')})

[2 部品を同じプレートに並べた 3MF](print/spacer_lock_kit.3mf) では、`Spacer` に PLA、`SpacerKey` に PETG を割り当ててスライスする。

## 下のバーからの位置 (下のバーの上端から下へ)

| | 1 足 | 2 足 |
|---|---|---|
| 1 段目の爪の先 | {cm(first)} | {cm(first)} |
| 2 段目の爪の先 | | {cm(first + pitch)} |
| 一番下のスリッパの下端 | {cm(bottom(1))} | {cm(bottom(2))} |

フックの上端は上のバーの上端から {cm(hg['top'] - hg['upper_top'])} 上に出る。

## 寸法の前提

| 項目 | 値 | パラメータ (`gen.py`) |
|---|---|---|
| 下のバー: 裏と壁の隙間 / 太さ / 高さ | {p['bar_gap']:.0f} / {p['bar_d']:.0f} / {p['bar_h']:.0f} mm (奥行きは実物の隙間から推定) | `bar_gap`, `bar_d`, `bar_h` |
| 上のバー: 裏と壁の隙間 / 太さ / 高さ | {p['upper_gap']:.0f} / {p['upper_d']:.0f} / {p['upper_h']:.0f} mm (測った値) | `upper_gap`, `upper_d`, `upper_h` |
| 下のバーの上端から上のバーの上端まで | {p['upper_rise']:.0f} mm (実物での上下のずれから推定) | `upper_rise` |
| 上のバーを挟む前後の余裕 | 片側 {p['upper_depth_clr']:g} mm、合計 {2*p['upper_depth_clr']:g} mm (フック内寸 {p['upper_d'] + 2*p['upper_depth_clr']:g} mm) | `upper_depth_clr` |
| 上のバーの天井側の余裕 | {p['bar_clr']:g} mm | `bar_clr` |
| つま先から甲の入り口まで | {p['toe_box']:.0f} mm (冬用スリッパで測った値) | `toe_box` |
| 下のバーの下端から 1 段目の爪の先まで | {first_prong(p):.0f} mm ({p['insert_clear']:.0f} mm 以上要る) | 繋ぎの長さで決まる |
| 2 段目より下: 爪の先から上のラックの U の底まで | {p['insert_clear']:.0f} mm 以上 | `insert_clear` |
| スリッパの長さ / 上下のスリッパの間 | {p['slipper_len']:.0f} mm / {p['stack_margin']:.0f} mm | `slipper_len`, `stack_margin` |
| スリッパの底の厚さ | {p['sole_t']:.0f} mm (冬用で測った値) | `sole_t` |
| スリッパの底が通る隙間 | {sole_gap(p):.0f} mm (ピンの頭の前 (壁から {sole_back(p):.1f} mm) に、底と余裕 {p['sole_margin']:.0f} mm) | `sole_t`, `sole_margin` |
| 甲の側面を挟む隙間 | {p['clamp_gap']:.0f} mm (冬用の厚いスリッパ向け) | `clamp_gap` |

## 印刷

`print/` の 3MF は、刷る向きにしてベッドの真ん中に置いてある。`print/sliced/` は Bambu Studio でスライス済みの 3MF
(A1 mini 0.4 mm ノズル、0.20mm Standard、Bambu PLA Basic、壁 2 周、インフィル 15%) で、そのまま開いてプリンタに送れる。

{print_table}

改訂したフックと当てのはまり具合は、実物での確認が必要。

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
部品とバー (棒と両端の脚) に当たらないことを SolidCraft の干渉チェックで確かめる。
"""
    open("README.md", "w").write(text)

if __name__ == "__main__":
    main()
