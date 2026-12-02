"""README.md を gen.py の寸法と、designs/ の実際の体積と、スライスの結果から書く (build.sh が呼ぶ)。"""
import json, math, os, subprocess, sys
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, hook_path, leg_path, opening, hub_cone_c, leg_z

RAW = "https://raw.githubusercontent.com/toshi17/print-lab/main/octopus-hook/designs/octopus-hook.sc"
REF = "https://item.rakuten.co.jp/nattyandco/item-0414/"

def bodies():
    out = subprocess.run(["solidcraft-cli", "eval", "designs/octopus-hook.sc", "--quiet", "--json-out", "/dev/stdout"],
                         capture_output=True, text=True, check=True)
    return {b["name"]: b for b in json.loads(out.stdout)["bodies"]}

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    p = P
    b = bodies()
    lo = [min(v["bbox"]["min"][i] for v in b.values()) for i in range(3)]
    hi = [max(v["bbox"]["max"][i] for v in b.values()) for i in range(3)]
    h, lp = hook_path(p), leg_path(p)
    span = 2 * (lp["tip"][0] + p["leg_d"]/2)
    import strength
    srows, sF = strength.rows()
    strength_table = "\n".join(f"| {n} | {s:.1f} MPa | {st:.1f} MPa | {st/s:.1f} 倍 |" for n, s, st, note in srows)
    sr = json.load(open("print/slice_result.json")) if os.path.exists("print/slice_result.json") else {"parts": {}}
    v = sr["parts"].get("octopus-hook")
    proc = sr.get("process_overrides", {})
    sliced = (f"{v['minutes']//60} 時間 {v['minutes']%60} 分、{v['grams']} g (うちサポート {v['support_grams']} g)" if v else "-")
    app = "https://solidcraft.io/app/?open=" + quote(RAW, safe="")
    tip_h = leg_z(p) - p["leg_d"]/2
    text = f"""# タコ足フック

ハンガーパイプに掛けて、4 本の足にバッグ、帽子、ベルト、ネクタイなどを 1 つずつ掛けるフック。
上のフックのまわりで足が回るので、奥の物も手前に回して取れる。下の輪に、もう 1 つのタコ足フックを掛けてつなげられる。
[参考にした商品]({REF}) (4 脚フック式ハンガー、高さ約 15.5 cm、幅約 10 cm、ABS) のサイズ図に合わせ、3D プリンタで 1 回で刷れるようにした。

![全体](images/overview.png)

左: 斜めから。中: 正面から。右: 手前半分を切った断面 (グレーがフックと連結の輪、オレンジが足の付いた胴)。

**ブラウザで見る (SolidCraft Web)**: [タコ足フック]({app})

## 形

| | 値 (商品) | パラメータ (`gen.py`) |
|---|---|---|
| 大きさ | 幅 {span:.0f} mm (約 10 cm) x 高さ {hi[2] - lo[2]:.0f} mm (約 15.5 cm) | `leg_reach`, `height` |
| フックの輪 | 外の幅 {p['loop_w']:.0f} mm、棒の太さ {p['rod_d']:.0f} mm | `loop_w`, `rod_d` |
| 掛けられるパイプ | 直径 {p['pipe_d']:.0f} mm まで (2.5 cm まで)。フックの先と軸の間の入口が {opening(p):.1f} mm | `pipe_d`, `tip_deg`, `shaft_above` |
| 筒 | 太さ {2*p['barrel_r']:.0f} mm、上端の高さ {p['barrel_top']:.0f} mm | `barrel_r`, `barrel_top` |
| 足 | {p['legs']} 本、太さ {p['leg_d']:.0f} mm。下の高さ {tip_h:.0f} mm (約 2.5 cm)、立ち上がり {p['leg_rise']:.0f} mm (約 3.5 cm) | `legs`, `leg_d`, `leg_rise` |
| 連結の輪 | 穴 {2*p['ring_ri']:.0f} mm (上は尖らせてある)、外 {2*p['ring_ro']:.0f} mm | `ring_ri`, `ring_ro` |
| 回る部分の隙間 | {p['gap']} mm (面に垂直に) | `gap` |

商品のサイズ図の写真と同じ向き・縮尺でモデルを撮って並べ、違うところを直す、をくり返して形を合わせた。
残した違いと理由:

- **回る部分をはめ込んだまま 1 回で刷る**。フック (と連結の輪) と、足の付いた胴は別の体で、隙間 {p['gap']} mm で離してある。
  フックの軸の下の「つば」(上下が 45 度の円錐) の上に、胴の下のふくらみの 45 度の円錐が乗って回る。
  商品は筒の中で回るが、見た目は同じ (筒は胴と一体で、軸が穴を通る)。
- **棒が太い** (商品は金属のように細い)。PLA で、全体を立てて刷るので、フックの輪の横の曲げが層をはがす向きになる (強さの見積もり)。
- **フックの先の巻き込みが浅く、軸のまっすぐな部分が短い** (先 {p['tip_deg']:.0f} 度、まっすぐな部分 {p['shaft_above']:.0f} mm。商品は約 205 度、約 19 mm)。
  棒が太い分、どちらも商品に合わせると、パイプが通る入口が 25 mm より狭くなる。
- **足の付け根の下面は、胴の下の円錐に沿って 45 度に削ってある**。水平な下面 (サポートが要る) を軸から {p['clear_r']:.0f} mm より外にして、
  足の下のサポートが回る部分の隙間に入らないようにするため。
- 連結の輪の穴の上は 45 度で尖らせた (サポートなしで刷るため)。

## 印刷

`print/octopus-hook.3mf` は掛けたときと同じ向き (フックが上) でベッドの真ん中に置いてあり、フックと胴は 1 つの物体の 2 つの部品にしてある
(別々の物体にすると、Bambu Studio が互いの G-code が衝突していると判断して止まる)。
`print/sliced/` は Bambu Studio でスライス済みの 3MF (A1 mini 0.4 mm ノズル、{sr.get('process', '-')}、{sr.get('filament', '-')}、
壁 {proc.get('wall_loops', '-')} 周、インフィル {proc.get('sparse_infill_density', '-')}) で、そのまま開いてプリンタに送れる。

- 印刷時間と重さ: {sliced}
- サポート: 通常 (格子) のサポートを、ベッドの上からだけ (`support_on_build_plate_only`)、{proc.get('support_threshold_angle', '-')} 度より寝た面に付ける。
  付くのは、水平な足の下、フックの先の下、つばの下のまわり。
  ツリーのサポートは枝が斜めに伸びて、胴のふくらみの下 (回る部分の隙間の入口) まで入り込むので使わない。
  スライスした G-code で、サポートが足の下面の高さ ({tip_h:.1f} mm) より上で軸から {p["clear_r"]:.0f} mm より内に入らないことを `check_supports.py` で確かめる。
- フックの輪の頂上の内側は、真下が S 字の棒なのでベッドからのサポートが届かず、サポートなしのアーチ (内の半径 {p['loop_w']/2 - p['rod_d']:.1f} mm) で刷る。
  少し垂れるかもしれない。
- 刷り終えたら、サポートを外し、胴を手で回して、つばとの間の薄いくっつきを切る。

まだ実物で印刷していない。回る部分の隙間 ({p['gap']} mm) で胴が回らないときは `gap` を広げる。

## 強さの見積もり

足 1 本に {strength.LEG_KG} kg、連結の輪に {strength.RING_KG} kg を掛けた重さの {strength.LOAD_FACTOR:.0f} 倍 (全体 {sF:.0f} N) と、
足の先を横から {strength.PUSH_N:.0f} N で押したときの、弱いところの応力 (`strength.py`、手計算)。
全体を立てて刷るので、上下に引っ張る向きは層をはがす向き ({strength.PLA_ACROSS:.0f} MPa) で見て、壁 6 周の分を {strength.FILL} 倍している。
水平な足の曲げは層に沿う向き ({strength.PLA_IN_LAYER:.0f} MPa) で見る。
一番弱いのはフックの輪の横で、パイプに乗る頂点から {h['Rp']:.1f} mm 横にずれたところが曲げられる。

| 場所 | 応力 | 強さ (実効) | 余裕 |
|---|---|---|---|
{strength_table}

## 作り直しと確認

```sh
./build.sh          # gen.py の P を変えたら、designs/、print/ (スライス済みも)、画像、README を作り直す
python3 check.py    # 回る部分の隙間
python3 check_supports.py  # スライスしたサポートが回る部分の隙間に入っていないか
python3 strength.py # 弱いところの応力と余裕
```

`check.py` は、刷ったまま (胴が浮いている) と、掛けたとき (胴が {p['gap']*math.sqrt(2):.2f} mm 下がってつばに乗る) の 2 つの状態で、
フックを 15 度ずつ回しながら、胴と足とのいちばん近いところの距離を SolidCraft で測る。
刷ったままでは隙間が {p['gap']} mm 以上 (くっつかない)、掛けたときはつばの円錐で接するだけで重ならないことを確かめる。
"""
    open("README.md", "w").write(text)

if __name__ == "__main__":
    main()
