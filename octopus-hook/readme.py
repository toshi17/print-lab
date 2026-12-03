"""README.md を gen.py の寸法と、designs/ の実際の体積と、スライスの結果から書く (build.sh が呼ぶ)。"""
import json, math, os, subprocess, sys
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, hook_path, opening, base_z, thread_name, bar_geom, PLATE_GAP

RAW = "https://raw.githubusercontent.com/toshi17/print-lab/main/octopus-hook/designs"
REF = "https://item.rakuten.co.jp/nattyandco/item-0414/"
PLA = 1.24      # g/cm3

def app(k): return "https://solidcraft.io/app/?open=" + quote(f"{RAW}/{k}.sc", safe="")

def bodies(k):
    out = subprocess.run(["solidcraft-cli", "eval", f"designs/{k}.sc", "--quiet", "--json-out", "/dev/stdout"],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)["bodies"]

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    p = P
    asm = bodies("assembly")
    lo = [min(v["bbox"]["min"][i] for v in asm) for i in range(3)]
    hi = [max(v["bbox"]["max"][i] for v in asm) for i in range(3)]
    vol = {k: bodies(k)[0]["volume_mm3"] / 1000 for k in ("hook", "hook_bar", "body", "base")}
    g = bar_geom(p)
    zn, hb, zf = base_z(p)
    h = hook_path(p)
    import strength
    srows, sF = strength.rows()
    strength_table = "\n".join(f"| {n} | {s:.1f} MPa | {st:.1f} MPa | {st/s:.1f} 倍 |" for n, s, st, note in srows)
    sr = json.load(open("print/slice_result.json")) if os.path.exists("print/slice_result.json") else {"parts": {}}
    proc = sr.get("process_overrides", {})
    names = {"hook": "フック", "hook_bar": "角棒用のフック", "body": "胴と足", "base": "連結の輪とつば"}
    pose = {"hook": "寝かせる (背中の平らな面を下)", "hook_bar": "寝かせる (背中の平らな面を下)",
            "body": "立てる (足とふくらみの下を下)", "base": "立てる (輪を下)"}
    lines = ["| 部品 | 刷る向き | 体積 | 印刷時間 | フィラメント |", "|---|---|---|---|---|"]
    tm_total = g_total = 0
    for k in ("hook", "hook_bar", "body", "base"):
        v = sr["parts"].get(k)
        tm = f"{v['minutes']//60} 時間 {v['minutes']%60} 分" if v else "-"
        gr = f"{v['grams']} g" if v else "-"
        if v and k != "hook_bar":
            tm_total += v["minutes"]; g_total += v["grams"]
        lines.append(f"| `{k}` {names[k]} | {pose[k]} | {vol[k]:.1f} cm³ | {tm} | {gr} |")
    lines.append(f"| 合計 (hook、body、base) | | {vol['hook'] + vol['body'] + vol['base']:.1f} cm³ | {tm_total//60} 時間 {tm_total%60} 分 | {g_total:.1f} g |")
    print_table = "\n".join(lines)
    def plate_line(k, name):
        v = sr["parts"].get(k)
        return f"- `{k}` ({name}): " + (f"{v['minutes']//60} 時間 {v['minutes']%60} 分、{v['grams']} g、サポートなし" if v else "-")
    plate_lines = "\n".join([plate_line("plate", "丸いフック、胴、base"), plate_line("plate_bar", "角棒用のフック、胴、base")])
    dm = p["rod_d"] + 2*p["thread_clr"]
    text = f"""# タコ足フック

ハンガーパイプに掛けて、4 本の足にバッグ、帽子、ベルト、ネクタイなどを 1 つずつ掛けるフック。
上のフックのまわりで足が回るので、奥の物も手前に回して取れる。下の輪に、もう 1 つのタコ足フックを掛けてつなげられる。
[参考にした商品]({REF}) (4 脚フック式ハンガー、高さ約 15.5 cm、幅約 10 cm、ABS) のサイズ図に合わせた。
3 つの部品をそれぞれサポートなしで刷り、ネジでつなぐ。

![全体](images/overview.png)

左: 斜めから。中: 正面から。右: 手前半分を切った断面 (グレーがフック、オレンジが胴と足、緑が連結の輪とつば)。

**ブラウザで見る (SolidCraft Web)**:
[組んだ状態]({app('assembly')}) ·
[角棒用のフックで組んだ状態]({app('assembly_bar')}) ·
[フック]({app('hook')}) ·
[角棒用のフック]({app('hook_bar')}) ·
[胴と足]({app('body')}) ·
[連結の輪とつば]({app('base')})

## 部品と組み方

![刷る向きの部品](images/parts.png)

| 部品 | 中身 |
|---|---|
| `hook` | 丸い輪のフック、S 字、まっすぐな軸 (太さ {p['rod_d']:g} mm)。軸の先 {p['hole_depth'] + 1:g} mm にオスネジ ({thread_name(p['rod_d'])}: 直径 {p['rod_d']:g} mm、ピッチ {p['thread_p']:g} mm、60 度) |
| `hook_bar` | `hook` の代わりに付ける、角棒 (高さ {p['bar_h']:g} mm、奥行き {p['bar_w']:g} mm) 用のフック。軸とネジは `hook` と同じ (「角棒用のフック」) |
| `body` | 足の付け根のふくらみ、細長い筒、4 本の足。軸が通る穴 (直径 {p['rod_d'] + 2*p['bore_clr']:g} mm) |
| `base` | 連結の輪と、胴を受けるつば (直径 {2*p['flange_r']:g} mm)。つばの上から深さ {p['hole_depth']:g} mm のメスネジ ({thread_name(round(dm, 4))}) |

1. フックの軸を、胴の筒の上から通す。
2. 胴の下に出た軸の先に、`base` をねじ込む (右ねじ)。軸の先が穴の底に当たって止まるまで、しっかり締める。
3. 胴はつばの上に乗って、軸のまわりに回る。

ネジは、刷ったネジがはまるように、メスネジを片側 {p['thread_clr']:g} mm 大きくしてある。
きついときは `thread_clr` を、軸と筒の穴の間がきついときは `bore_clr` (片側 {p['bore_clr']:g} mm) を広げる。
`base` は下から見て時計回り (上から見て反時計回り) に締まるので、胴を上から見て時計回りに回すと、つばとの摩擦で `base` がゆるむ向きの力がかかる。ゆるむようなら、締め直すか、ネジに接着剤を少し付ける。

## 角棒用のフック

![角棒用のフック](images/hook_bar.png)

左と中: 角棒 (ベージュ、仮の形) に掛けたところ。右: 掛ける途中 (角棒を奥の返しの下に入れたところ)。

高さ {p['bar_h']:g} mm、奥行き {p['bar_w']:g} mm の角棒に掛けるフック。`hook` と付け替えて使う (胴と `base` は同じ)。

- 角棒の上に乗る四角い「?」形。手前の脚は角棒の前の面に沿って下り、角棒の下で S 字に曲がって軸に入る。
  軸が角棒の真ん中の真下に来るので、まっすぐにぶら下がる。
- 奥は、角棒の上の面から {p['bar_lip']:g} mm だけ返す。**角棒の奥に、返しの棒 ({p['rod_d']:g} mm) が入るすき間が要る**。
- 角棒の前後の面との隙間は {p['bar_clr']:g} mm。内側の角の丸みは、角棒の角が当たらないように隙間より小さくしてある。
- 掛け方: フックを掛ける位置より {p['bar_lip'] + p['bar_clr']:g} mm 高く持ち、角棒の手前から奥へ動かす。奥の返しが角棒の上を越えて後ろへ回り、
  角棒がフックの内側に入る。そのまま下ろして、上の棒を角棒に乗せる。
  そのため、角棒の下の面と S 字の間を {p['bar_lip'] + p['bar_clr']:g} mm 空けてある。`check.py` でこの道筋で当たらないことを確かめる。
- 全体の高さは {g['height']:.0f} mm (丸いフックは {p['height']:.0f} mm)。

角棒の寸法は `gen.py` の `bar_h`、`bar_w`、返しの長さは `bar_lip` で変えられる。

## 形

| | 値 (商品) | パラメータ (`gen.py`) |
|---|---|---|
| 大きさ | 幅 {2*(p['leg_reach'] + p['leg_d']/2):.0f} mm (約 10 cm) x 高さ {hi[2] - lo[2]:.0f} mm (約 15.5 cm) | `leg_reach`, `height` |
| フックの輪 | 外の幅 {p['loop_w']:.0f} mm、棒の太さ {p['rod_d']:g} mm | `loop_w`, `rod_d` |
| 掛けられるパイプ | 直径 {p['pipe_d']:.0f} mm まで (2.5 cm まで)。フックの先と軸の間の入口が {opening(p):.1f} mm | `pipe_d`, `tip_deg`, `shaft_above` |
| 筒 | 太さ {2*p['barrel_r']:g} mm (約 16 mm)、上端の高さ {p['barrel_top']:.0f} mm | `barrel_r`, `barrel_top` |
| 足 | {p['legs']} 本、太さ {p['leg_d']:g} mm。下の高さ {zf:.0f} mm (約 2.5 cm)、立ち上がり {p['leg_rise']:.0f} mm (約 3.5 cm) | `legs`, `leg_d`, `leg_rise` |
| 連結の輪 | 穴 {2*p['ring_ri']:g} mm (上は尖らせてある)、外 {2*p['ring_ro']:g} mm | `ring_ri`, `ring_ro` |

商品のサイズ図の写真と同じ向き・縮尺でモデルを撮って並べ、違うところを直す、をくり返して形を合わせた。
残した違いと理由:

- **棒が太い** (商品は金属のように細い)。フックは寝かせて刷り、輪の曲げを層に沿う向きにしても、太さ {p['rod_d']:g} mm で余裕 {min(st/s for n, s, st, note in srows):.1f} 倍 (強さの見積もり)。
- **フックの先の巻き込みが少し浅く、軸のまっすぐな部分が短い** (先 {p['tip_deg']:.0f} 度、まっすぐな部分 {p['shaft_above']:.0f} mm。商品は約 205 度、約 19 mm)。
  商品に合わせると、パイプが通る入口が 25 mm より狭くなる。
- **足の下の高さが {zf:.0f} mm** (商品は約 2.5 cm)。`base` のメスネジの穴の分、つばが輪から上に離れる。
- **連結の輪の穴の上は 45 度で尖らせた** (サポートなしで刷るため)。

## 印刷

`print/` の 3MF は刷る向きにしてベッドの真ん中に置いてある。`print/sliced/` は Bambu Studio でスライス済みの 3MF
(A1 mini 0.4 mm ノズル、{sr.get('process', '-')}、{sr.get('filament', '-')}、壁 {proc.get('wall_loops', '-')} 周、インフィル {proc.get('sparse_infill_density', '-')}、{proc.get('curr_bed_type', 'Cool Plate')}) で、
そのまま開いてプリンタに送れる。どの部品もサポートは要らない。

{print_table}

### 1 枚のプレートでまとめて刷る

![1 枚のプレート](images/plate.png)

`print/plate.3mf` (丸いフック) と `print/plate_bar.3mf` (角棒用のフック) は、フック、胴、`base` を刷る向きで 1 枚のプレートに並べたもの
(部品の間 {PLATE_GAP:g} mm)。スライス済みの `print/sliced/plate.gcode.3mf`、`print/sliced/plate_bar.gcode.3mf` を送れば 1 回で全部刷れる。

{plate_lines}

ネジのはめあいを先に確かめたいときは、部品ごとの 3MF で `hook` と `base` だけを先に刷る。

- フックは背中を {p['hook_flat']:g} mm 平らに削ってあり、そこを下にして寝かせて刷る。軸のオスネジも横向きに刷られ、下側の山が少し平らになる。
- 足は下を {p['leg_flat']:g} mm 平らに削ってあり、ふくらみの下と同じ面でベッドに乗る。
- まだ実物で印刷していない。ネジのはめあいは、`hook` と `base` を先に刷って確かめるとよい (2 つで約 30 分)。

## 強さの見積もり

足 1 本に {strength.LEG_KG} kg、連結の輪に {strength.RING_KG} kg を掛けた重さの {strength.LOAD_FACTOR:.0f} 倍 (全体 {sF:.0f} N) と、
足の先を横から {strength.PUSH_N:.0f} N で押したときの、弱いところの応力 (`strength.py`、手計算)。
層に沿う向き {strength.PLA_IN_LAYER:.0f} MPa、層をはがす向き {strength.PLA_ACROSS:.0f} MPa に、壁 6 周の分を {strength.FILL} 倍している。
一番弱いのはフックの輪の横で、パイプに乗る頂点から {h['Rp']:.1f} mm 横にずれたところが曲げられる。

| 場所 | 応力 | 強さ (実効) | 余裕 |
|---|---|---|---|
{strength_table}

## 作り直しと確認

```sh
./build.sh          # gen.py の P を変えたら、designs/、print/ (スライス済みも)、画像、README を作り直す
python3 check.py    # 組んだ状態の当たり
python3 strength.py # 弱いところの応力と余裕
```

`check.py` は、組んだ状態 (`designs/assembly.sc`) で胴を 15 度ずつ回しながら、胴とフック、胴と `base` のいちばん近いところの距離を SolidCraft で測る。
軸と筒の穴の間が {p['bore_clr']:g} mm 以上空き、胴はつばの上に接するだけで重ならないことを確かめる。
ネジは、`base` を 1 ピッチの間で少しずつ動かして山の位置が合うところを探し、そこでオスとメスの山が重ならないことを確かめる。
角棒用のフックは、角棒を上に乗せた位置から、奥の返しの下まで下げて奥へ抜く道筋で、フックと重ならないことを確かめる (逆にたどれば掛けられる)。
"""
    open("README.md", "w").write(text)

if __name__ == "__main__":
    main()
