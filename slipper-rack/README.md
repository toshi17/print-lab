# スリッパラック

洗面台の扉の取っ手 (上から見るとコの字の棒) に掛けて、スリッパを左右並べて 1 足ずつ掛ける。
部品をつないで縦に増やせる。26cm のスリッパを想定。

![全体](images/overview.png)

左: 取っ手 (ベージュ、仮の形) に 1 段目、繋ぎ、2 段目を掛けた様子。右: 横から見たところ。

**ブラウザで見る (SolidCraft Web)**:
[全体](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fassembly.sc) ·
[1 段目](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Ftop.sc) ·
[繋ぎ](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Flink.sc) ·
[2 段目以降](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Frack.sc)

## 部品

| | 部品 | 高さ | 体積 (PLA で中まで埋めた場合) | 役割 |
|---|---|---|---|---|
| <img src="images/top.png" width="160"> | `top` 1 段目 | 147 mm | 101 cm³ (約 126 g) | 上に取っ手の棒に掛けるフック。これだけで 1 足掛けられる |
| <img src="images/link.png" width="160"> | `link` 繋ぎ | 85.8 mm | 32 cm³ (約 39 g) | 上下のラックの間隔を空ける |
| <img src="images/rack.png" width="160"> | `rack` 2 段目以降 | 153.8 mm | 77 cm³ (約 96 g) | 上のキーホールで繋ぎに掛ける |

組み方: `top` → `link` → `rack` → `link` → `rack` …

## 掛け方

1. 背板と U 字フックの間 (20 mm) に、スリッパをかかとから上から差し込む。
2. U の 2 本の爪がそれぞれの甲の内側に入り、甲の内側の側面が爪と真ん中の円板の間 (7 mm) に挟まる。
3. つま先の奥が爪の先に乗って止まる。足裏は扉側、甲が手前を向く。

連結: 下の部品のタブのキーホール (大きい穴) に上の部品のピン 2 本を通し、10 mm 下げて掛ける。

## 寸法の前提

| 項目 | 値 | パラメータ (`gen.py`) |
|---|---|---|
| 取っ手の棒と扉の隙間 | 25 mm (写真から読み取り) | `bar_gap` |
| 棒の太さ (手前から奥) | 10 mm (写真から読み取り) | `bar_d` |
| 棒の高さ (上下) | 15 mm (推定) | `bar_h` |
| 取っ手の上端から扉の下端 | 約 500 mm | |
| 上下の爪の先の間隔 | 188 mm (上のかかとと下のつま先が約 9 cm 重なる) | `link_hp`, `rack_hp` |
| スリッパの底が通る隙間 | 20 mm | `sole_gap` |
| 甲の側面を挟む隙間 | 7 mm (推定) | `clamp_gap` |

取っ手の上端から見て、1 段目の爪の先は約 -3 cm、2 段目のスリッパの下端は約 -49 cm。

## 印刷

- 向き: 立てた向き (`print/` のファイルの向きのまま)。
- サポート: ツリー (自動)。U の底、円板と軸、取っ手のフックの天井と返しの下に付く。
- 未確認: まだ実物で印刷していない。挟む隙間、取っ手のフックのはまり具合は 1 つ刷ってから合わせる。

## 作り直し

`gen.py` の `P` の値を変えて `./build.sh` を実行する。
