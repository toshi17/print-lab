# スリッパラック

洗面所のタオル掛け (上下 2 本のバー) に掛けて、スリッパを左右並べて 1 足ずつ掛ける。
ラックと繋ぎを交互につないで縦に増やせる (ここでは 2 段)。26cm の冬用スリッパを想定。

![全体](images/overview.png)

左: タオル掛け (ベージュ、仮の形) にフック、繋ぎ、ラック、繋ぎ、ラックを掛け、両方の段にスリッパの代わりの形 (オレンジ) を掛けた様子。右: 横から見たところ。

**ブラウザで見る (SolidCraft Web)**:
[全体](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fassembly.sc) ·
[バー用フック](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fhanger.sc) ·
[ラック](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Frack.sc) ·
[繋ぎ](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Flink.sc) ·
[短い繋ぎ](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Flink_short.sc) ·
[短い繋ぎで組んだ全体](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fassembly_short.sc) ·
[傾斜爪の試作](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Frack_tilted.sc) ·
[傾斜爪の試作を組んだ全体](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fassembly_tilted.sc) ·
[傾斜爪 10°](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Frack_tilted_10.sc) ·
[傾斜爪 10°で組んだ全体](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fassembly_tilted_10.sc)

## 部品

| | 部品 | 高さ | 体積 (PLA で中まで埋めた場合) | 役割 |
|---|---|---|---|---|
| <img src="images/hanger.png" width="160"> | `hanger` バー用フック | 120.8 mm | 67.0 cm³ (約 83 g) | 上のバーに掛ける。下のピンで繋ぎを吊る |
| <img src="images/spacer.png" width="160"> | `spacer` 当て | 17.0 mm | 43.4 cm³ (約 54 g) | フックの背板のレールにはめて、下のバーの裏に入れる。ラックが前に倒れようとする力を受ける |
| <img src="images/rack.png" width="160"> | `rack` ラック | 167.8 mm | 75.6 cm³ (約 94 g) | スリッパ 1 足を掛ける |
| <img src="images/rack_tilted.png" width="160"> | `rack_tilted` 傾斜爪の試作 | 167.8 mm | 75.7 cm³ (約 94 g) | つま先を壁側に寄せて掛ける比較用ラック |
| <img src="images/rack_tilted_10.png" width="160"> | `rack_tilted_10` 傾斜爪 10° | 167.8 mm | 75.7 cm³ (約 94 g) | 5°版と同じ連結部で傾きだけを増やした比較用ラック |
| <img src="images/link.png" width="160"> | `link` 繋ぎ | 168.8 mm | 45.8 cm³ (約 57 g) | フックと 1 段目の間、ラックの間を空ける |
| <img src="images/link_short.png" width="160"> | `link_short` 短い繋ぎ | 133.8 mm | 36.3 cm³ (約 45 g) | フックの直下に使い、1 段目を高くする |

組み方: `hanger` (+ `spacer`) → `link` → `rack` → `link` → `rack` … (2 足なら link 2 つ、rack 2 つ)

1 段目を高くしたいときは、`hanger` の直下だけ `link_short` に交換する。標準より 35 mm 短く、
下のバーの下端から 1 段目の爪の先までが 177 mm になる。段間には標準の `link` を使い、段の間隔は 28.5 cm を確保する。

`rack_tilted` は U 字フックを底の内側から壁側へ 5° 傾けた試作。差し込み時に連結タブを避けるため、U 字フックだけを 2 mm 手前に寄せ、標準に比べて爪先が約 4 mm 壁側へ寄る。
標準の `rack` と入れ替えて使い、スリッパを少し壁側に傾けて差し込む。厚さ 50 mm の硬い底を模した CAD モデルでは、まっすぐ持ち上げる途中で爪への干渉が出る。掛け外しと回り込みへの効果は実物で比較する。

`rack_tilted_10` は前後位置を 5° 版に合わせ、爪を壁側へ 10° 傾けた比較用モデル。爪先は標準より約 10 mm、5° 版より約 6 mm 壁に近い。

### 爪先の回り止めキャップ（試作）

![左右のキャップ](images/tip_caps_30.png)

`tip_caps_30` は爪先にかぶせる左右一組のキャップ。左は左、右は右へ、爪の外縁から 30 mm 張り出す。
標準、5° 版、10° 版の爪は幅 10 mm × 厚さ 8 mm で共通。
キャップの差し込み穴は深さ 14 mm、横と前後のすき間は各面 0.15 mm。
はめ合いのきつさと、スリッパの回転を抑える効果は実物で確認する。

[キャップ左右一組](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Ftip_caps_30.sc) · [10° 版に装着した状態](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Frack_tilted_10_caps.sc)

`tip_caps_30_upright` は同じ張り出し量と差し込み穴で、横腕を縦 10 mm × 前後 8 mm にした比較用モデル。横腕は元の試作より前後に 4 mm 薄く、縦に 7 mm 高い。
[縦長の横腕のキャップ](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Ftip_caps_30_upright.sc) · [10° 版への装着状態](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Frack_tilted_10_caps_upright.sc)

## 掛け方

1. 背板と U 字フックの間 (61 mm) に、スリッパをかかとから上から差し込む。
2. U の 2 本の爪がそれぞれの甲の内側に入り、甲の内側の側面が爪と真ん中の円板の間 (10 mm) に挟まる。
3. つま先の奥が爪の先に乗って止まる。足裏は壁側、甲が手前を向く。掛けたスリッパは壁から約 10.3 cm 手前まで出る。

甲を爪にかぶせ終わるまでは、足裏が背板と U の間にあってスリッパを傾けられない。
そのため、爪の先の上に、つま先から甲の入り口までの長さ (15.0 cm) と余裕の空きが要る。
1 段目は、下のバーの下端から爪の先までを 21.2 cm 空けて、バーが通り道にかからないようにしている
(下のバーは壁から 8.5 cm 前まで出ているので、足裏をバーの前に通すとラックが深くなる)。
2 段目より下は上のラックの U が通り道にかかるので、爪の先から上のラックの U の底まで 16.0 cm 以上空けている。

上下のスリッパは重ねられない。上の段の足裏は U の後ろで押さえられていて、下の段の甲の前に逃げられないため。
そのためラックの間隔は、上のスリッパの下端と下のスリッパの上端の間に 1.0 cm 空くように 28.5 cm にしている
(これで下の爪の先の上にも、掛けるための空きがある)。2 足以上掛けるときは、下の段から掛ける。

連結: キーホールは L 字。下の部品のタブの大きい穴に上の部品のピン 2 本を通し、10 mm 下げてから、横に 9.5 mm ずらしてカチッと止める
(タブを前から見て右へ。外すときは左へ戻して持ち上げる)。横にずらした後はピンが溝の壁で上下から押さえられるので、
片側だけにスリッパを掛けても部品が回らず、ピンも抜けない。

## フックの取り付け

フックはタオル掛けの上下 2 本のバーで押さえる。

- 上のバーに上から掛けて、重さを支える。
- 下のバーの裏に当て (`spacer`、壁から 6.5 cm まで届く塊) が入る。スリッパは壁から前に出ているので、
  その重さでラックの上が壁から離れようとし、フックの下を手前に引く。当てが下のバーの裏に当たってそれを止める。
  レールの高さは実物の下のバーに合わせ、当てはバーの上下に各 1 mm ずつはみ出す。
  バーの裏には 0.5 mm の差し込み余裕を残す。
- 当ては別の部品にしている。フックの背板は上下のバーの裏を通るので、上のバーの裏の隙間 (25 mm) を通れない大きな当ては付けられない。
- 付け方:
  1. フックをタオル掛けの上から、バーの裏に沿って下ろし、上のバーに掛ける。
  2. 当てを上下のバーの間から、下のバーの上端より 0〜30 mm 上の高さで差し込み、壁に寄せる。
  3. 当ての溝をフックの背板のレールに上からはめて、下ろす。溝は上がふさがっていて、レールの上端に乗って止まる。
  4. 繋ぎ、ラックの順に掛ける。
- フックを上のバーまで伸ばすと、スリッパを掛ける空きをとって 175 mm を超えるので、フックと 1 段目のラックの間に繋ぎを 1 つ入れる。

### 上のバーの抜け止め（試作）

![抜け止めクリップ](images/lift_clip.png)

`lift_clip` は上段バーの前を覆う着脱式クリップ。下の爪がバーの下面に当たり、上の爪が `hanger` の天面を押さえる。
設計上は、バーに乗った位置から約 1.4 mm 上がると止まる。
A1 mini 用のスライス済みデータは Generic PETG を使用。クリップの保持力と着脱時のしなりは実物で確認する。

1. `hanger` と `spacer` を取り付けてから、クリップの下の爪を上段バーの下に差し込む。
2. クリップの上端を手前に引きながら持ち上げ、上の爪が `hanger` の天面を越えたら手を離す。
3. 外すときは上端を手前に引いて上の爪を外し、下へ抜く。

[抜け止めクリップのモデル](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Flift_clip.sc) · [上段バーに装着した状態](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fhanger_with_lift_clip.sc)

### 下のバーの抜け止め（差し替え用）

![下段バーの抜け止めを取り付けた状態](images/spacer_lock.png)

既存の `hanger` のレールに `spacer_lock` を付け、PETG の `spacer_key` を正面から見て右側から横に差し込む。
キーの先が下段バーの下面まで届き、ラックを持ち上げるとキーがバーに当たる。バーに乗った状態からの設計上の遊びは約 1.25 mm。
キーは溝で上下と前後を押さえ、左側に出るばね爪と右側のつまみで横を止める。

1. `hanger` をバーに掛けて奥まで下ろす。キーを入れる前に、`spacer_lock` のいちばん下が下段バーの上端より約 7 mm 上に来る高さで手前から差し込み、レールに沿って下ろす。
2. 右のつまみを押し、先端のばね爪が左まで抜けるところまで横に差し込む。
3. 外すときは左のばね爪を手前に押しながら、右のつまみを引いてキーを抜く。保持力と着脱時のしなりは実物で確認する。

[溝付きの当て](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fspacer_lock.sc) · [横差しキー](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fspacer_key.sc) · [下段バーに装着した状態](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fhanger_with_spacer_lock.sc)

[2 部品を同じプレートに並べた 3MF](print/spacer_lock_kit.3mf) では、`Spacer` に PLA、`SpacerKey` に PETG を割り当ててスライスする。

## 下のバーからの位置 (下のバーの上端から下へ)

| | 1 足 | 2 足 |
|---|---|---|
| 1 段目の爪の先 | 22.7 cm | 22.7 cm |
| 2 段目の爪の先 | | 51.2 cm |
| 一番下のスリッパの下端 | 49.8 cm | 78.3 cm |

フックの上端は上のバーの上端から 0.7 cm 上に出る。

## 寸法の前提

| 項目 | 値 | パラメータ (`gen.py`) |
|---|---|---|
| 下のバー: 裏と壁の隙間 / 太さ / 高さ | 65 / 20 / 15 mm (奥行きは実物の隙間から推定) | `bar_gap`, `bar_d`, `bar_h` |
| 上のバー: 裏と壁の隙間 / 太さ / 高さ | 25 / 19 / 14 mm (測った値) | `upper_gap`, `upper_d`, `upper_h` |
| 下のバーの上端から上のバーの上端まで | 61 mm (実物での上下のずれから推定) | `upper_rise` |
| 上のバーを挟む前後の余裕 | 片側 1 mm、合計 2 mm (フック内寸 21 mm) | `upper_depth_clr` |
| 上のバーの天井側の余裕 | 2 mm | `bar_clr` |
| つま先から甲の入り口まで | 150 mm (冬用スリッパで測った値) | `toe_box` |
| 下のバーの下端から 1 段目の爪の先まで | 212 mm (160 mm 以上要る) | 繋ぎの長さで決まる |
| 2 段目より下: 爪の先から上のラックの U の底まで | 160 mm 以上 | `insert_clear` |
| スリッパの長さ / 上下のスリッパの間 | 275 mm / 10 mm | `slipper_len`, `stack_margin` |
| スリッパの底の厚さ | 50 mm (冬用で測った値) | `sole_t` |
| スリッパの底が通る隙間 | 61 mm (ピンの頭の前 (壁から 13.1 mm) に、底と余裕 2 mm) | `sole_t`, `sole_margin` |
| 甲の側面を挟む隙間 | 10 mm (冬用の厚いスリッパ向け) | `clamp_gap` |

## 印刷

`print/` の 3MF は、刷る向きにしてベッドの真ん中に置いてある。`print/sliced/` は Bambu Studio でスライス済みの 3MF
(A1 mini 0.4 mm ノズル、0.20mm Standard、Bambu PLA Basic、壁 2 周、インフィル 15%) で、そのまま開いてプリンタに送れる。

| 部品 | 向き | サポート | 印刷時間 | フィラメント |
|---|---|---|---|---|
| `hanger` | 横に寝かせる | なし | 0 時間 57 分 | 35.0 g |
| `spacer` | 溝のふたを下にする | なし | 0 時間 20 分 | 16.3 g |
| `rack` | 横に寝かせる | ツリー (自動) | 2 時間 7 分 | 51.6 g (サポート 8.3 g) |
| `link` | 立てる | なし | 1 時間 40 分 | 31.0 g |
| `link_short` | 立てる | なし | 1 時間 21 分 | 24.8 g |
| `rack_tilted` | 横に寝かせる | ツリー (自動) | 2 時間 5 分 | 50.7 g (サポート 8.2 g) |
| `rack_tilted_10` | 横に寝かせる | ツリー (自動) | 2 時間 4 分 | 50.2 g (サポート 8.2 g) |
| `tip_caps_30` (左右一組) | 穴を上に向ける | なし | 14 分 | 5.4 g |
| `tip_caps_30_upright` (左右一組) | 穴を上に向ける | なし | 14 分 | 6.0 g |
| `lift_clip` (PETG) | 側面を下にする | なし | 19 分 | 2.1 g |
| `spacer_lock` | 溝のふたを下にする | なし | 26 分 | 18.4 g |
| `spacer_key` | 上面を下にする | なし | 9 分 | 2.9 g |

改訂したフックと当てのはまり具合は、実物での確認が必要。

## 強さの見積もり

冬用スリッパ 1 足 1.0 kg の 3 倍 (29 N) と、爪の先を横から 20 N で押したときの、弱いところの応力 (`strength.py`、手計算)。
PLA の強さは、層に沿う向き 40 MPa、層をはがす向き 15 MPa の半分 (壁とインフィルの分) とみている。
ラックを横に寝かせて刷るのは、爪と背板の曲げを層に沿う向きにするため (立てて刷ると爪は 0.3 倍で折れる)。

| 場所 | 応力 | 強さ (実効) | 余裕 |
|---|---|---|---|
| 爪を前後に押す (1 本) | 13.1 MPa | 20.0 MPa | 1.5 倍 |
| 爪を左右に押す (1 本) | 10.5 MPa | 20.0 MPa | 1.9 倍 |
| 円板と U の底のつなぎ目 | 0.2 MPa | 20.0 MPa | 81.4 倍 |
| 軸の付け根の曲げ | 4.7 MPa | 20.0 MPa | 4.2 倍 |
| ラックの背板の曲げ (軸の上) | 9.1 MPa | 20.0 MPa | 2.2 倍 |
| ピンの首の曲げ (1 本) | 1.1 MPa | 20.0 MPa | 17.9 倍 |
| キーホールの溝の上 (1 本) | 0.3 MPa | 20.0 MPa | 73.4 倍 |
| フックの天井 (上のバーの上) | 1.4 MPa | 20.0 MPa | 14.0 倍 |
| フックの背板の曲げ | 1.7 MPa | 20.0 MPa | 11.5 倍 |
| 片側だけ掛けたときのピンの首 | 4.1 MPa | 20.0 MPa | 4.9 倍 |
| 片側だけ掛けたときの溝の壁 | 1.0 MPa | 20.0 MPa | 19.8 倍 |

## 作り直しと確認

```sh
./build.sh          # gen.py の P を変えたら、designs/、print/ (スライス済みも)、画像、README を作り直す
python3 check.py    # 組んだ状態、連結の途中、スリッパを掛ける途中、全段に掛けた状態に当たりがないか
python3 strength.py # 弱いところの応力と余裕
```

`check.py` はスリッパの代わりの形 (底、甲、つま先) を各段に置き、掛けた位置から甲の入り口が爪の先に来る高さまで持ち上げて、
部品とバー (棒と両端の脚) に当たらないことを SolidCraft の干渉チェックで確かめる。
