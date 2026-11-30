# スリッパラック

洗面台の扉の取っ手 (上から見るとコの字の棒) に掛けて、スリッパを左右並べて 1 足ずつ掛ける。
ラックと繋ぎを交互につないで縦に増やせる。26cm のスリッパを想定。

![全体](images/overview.png)

左: 取っ手 (ベージュ、仮の形) にフック、ラック、繋ぎ、ラックを掛け、両方の段にスリッパの代わりの形 (オレンジ) を掛けた様子。右: 横から見たところ。

**ブラウザで見る (SolidCraft Web)**:
[全体](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fassembly.sc) ·
[取っ手用フック](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fhanger.sc) ·
[ラック](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Frack.sc) ·
[繋ぎ](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Flink.sc)

## 部品

| | 部品 | 高さ | 体積 (PLA で中まで埋めた場合) | 役割 |
|---|---|---|---|---|
| <img src="images/hanger.png" width="160"> | `hanger` 取っ手用フック | 120 mm | 44.5 cm³ (約 55 g) | 取っ手の棒に上から掛け、下のピンでラックを吊る |
| <img src="images/rack.png" width="160"> | `rack` ラック | 167.8 mm | 83.7 cm³ (約 104 g) | スリッパ 1 足を掛ける |
| <img src="images/link.png" width="160"> | `link` 繋ぎ | 168.8 mm | 65.0 cm³ (約 81 g) | ラックの間を空ける (2 足目から) |

組み方: `hanger` → `rack` → `link` → `rack` → `link` → `rack` …

## 掛け方

1. 背板と U 字フックの間 (25 mm) に、スリッパをかかとから上から差し込む。
2. U の 2 本の爪がそれぞれの甲の内側に入り、甲の内側の側面が爪と真ん中の円板の間 (7 mm) に挟まる。
3. つま先の奥が爪の先に乗って止まる。足裏は扉側、甲が手前を向く。

甲を爪にかぶせ終わるまでは、足裏が背板と U の間にあってスリッパを傾けられない。
そのため、爪の先の上に約 12.5 cm (つま先から甲の入り口まで) の空きが要る。
フックは取っ手の棒の下端から 1 段目の爪の先までを 13 cm 空けている。

上下のスリッパは重ねられない。上の段の足裏は U の後ろで押さえられていて、下の段の甲の前に逃げられないため。
そのためラックの間隔は、上のスリッパの下端と下のスリッパの上端の間に 1 cm 空くように 28.5 cm にしている
(これで下の爪の先の上にも、掛けるための空きが 13 cm 以上ある)。
2 足以上掛けるときは、下の段から掛ける。

連結: 下の部品のタブのキーホール (大きい穴) に上の部品のピン 2 本を通し、10 mm 下げて掛ける。

## 取っ手からの位置 (取っ手の上端から下へ)

| | 1 足 | 2 足 |
|---|---|---|
| 1 段目の爪の先 | 14.5 cm | 14.5 cm |
| 2 段目の爪の先 | | 43.0 cm |
| 一番下のスリッパの下端 | 41.6 cm | 70.1 cm |

洗面台の扉 (取っ手の上端から床まで約 60 cm) では 1 足まで。2 足には取っ手の下に約 71 cm 要る。

## 寸法の前提

| 項目 | 値 | パラメータ (`gen.py`) |
|---|---|---|
| 取っ手の棒と扉の隙間 | 25 mm (写真から読み取り) | `bar_gap` |
| 棒の太さ (手前から奥) | 10 mm (写真から読み取り) | `bar_d` |
| 棒の高さ (上下) | 15 mm (推定) | `bar_h` |
| 爪の先から上の空き | 130 mm (つま先から甲の入り口まで約 120 mm + 余裕) | `insert_clear` |
| 上下のスリッパの間 | 10 mm (スリッパの長さ 275 mm として) | `stack_margin`, `slipper_len` |
| スリッパの底が通る隙間 | 25 mm (底約 12 mm が、ピンの頭とタブの前を通れる) | `sole_gap` |
| 甲の側面を挟む隙間 | 7 mm (推定) | `clamp_gap` |

## 印刷

| 部品 | 向き | サポート |
|---|---|---|
| `hanger` | 横に寝かせる (フックの断面が上を向く向き) | なし |
| `rack` | 立てた向き | ツリー (自動)。U の底、円板と軸の下 |
| `link` | 立てた向き | なし |

`print/` のファイルはどれも立てた向き。`hanger` はスライサーで 90 度回して寝かせる。
まだ実物で印刷していない。挟む隙間と、取っ手のフックのはまり具合は 1 つ刷ってから合わせる。

## 作り直しと確認

```sh
./build.sh          # gen.py の P を変えたら、designs/ と print/ を作り直す
python3 check.py    # 組んだ状態、連結の途中、スリッパを掛ける途中、全段に掛けた状態に当たりがないか
```

`check.py` はスリッパの代わりの形 (底、甲、つま先) を各段に置き、掛けた位置から甲の入り口が爪の先に来る高さまで持ち上げて、
部品と取っ手 (棒と脚) に当たらないことを SolidCraft の干渉チェックで確かめる。
