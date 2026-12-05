# スリッパラックを TSX で書く試み

スリッパラックの 4 部品 (hanger、spacer、rack、link) を、SolidCraft の TypeScript パッケージ (TSX で部品を書く) で書き直したもの。
形は `../gen.py` の `piece(...)` と同じで、`compare.py` がそれを確かめる。
印刷用のファイル (`../designs/`, `../print/`) は今までどおり `../build.sh` (gen.py) が作り、このフォルダは使わない。

SolidCraft Web で開く:
[バー用フック](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Ftsx%2Fhanger.sc) ·
[当て](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Ftsx%2Fspacer.sc) ·
[ラック](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Ftsx%2Frack.sc) ·
[繋ぎ](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Ftsx%2Flink.sc)

## ファイル

| ファイル | 中身 |
|---|---|
| `params.ts` | gen.py の `P` と同じ寸法とコメント。各部品は `pick([...])` で使うものだけを SolidCraft のパラメータにする |
| `common.tsx` | 部品どうしで同じ形: `<Pins>` (2 本のピン)、`<Tab>` (連結タブと L 字のキーホール)、`dovetail` (蟻溝の断面)、`hangerGeom` (hanger の各高さ) |
| `hanger.tsx`, `spacer.tsx`, `rack.tsx`, `link.tsx` | 各部品。`<部品>.sc` はそこから作った設計 |
| `compare.py` | 部品ごとにパラメータを変えた 5〜6 通りで、gen.py の形と体積、面の数、外形、重心が一致することを確かめる |
| `setup.sh`, `build.sh` | パッケージを取ってきて入れる、型を確かめて全部品を作り `compare.py` を走らせる |

## 何がうれしいか

- 寸法は `defineParams` のパラメータで書き、計算は gen.py と同じように TS で書ける。
  パラメータに比例する数値は、パッケージが自動で SolidCraft の式 (`neck_d / 2 + clr` など) にする。
  `<部品>.sc` を開いてパラメータを変えると形が追従する (gen.py の版は数値で書かれていて追従しない)。
- 同じ形は function component にまとめられる (`<Pins p={p}>...</Pins>` は中身にピンを足して頭を丸める)。
- 辺を座標でなく、意味で選べる: `edges.parallel("y").and(edges.top())`。
- `tsc` が要素やプロパティの名前と型を確かめる (`<circle dia={...}>` は書いた時点でエラー)。
  部品が使うパラメータの名前も、`pick` と各関数の引数の型で確かめられる。
- タイムラインの各フィーチャーに `Fillet hanger.tsx:34` のように TSX の行が名前として付く
  (`tsconfig.json` の `"jsx": "react-jsxdev"` で。パッケージの README の `react-jsx` だと、関数や `.map` の中の要素の行がずれる)。

## 作り直す

```sh
bash slipper-rack/tsx/build.sh
```

`setup.sh` が SolidCraft の TypeScript パッケージ (npm 未公開) を、決めた commit から `.solidcraft/` に取ってきて入れる。
`build.sh` は型を確かめ、各部品の `.sc` を作り (保存して開き直し、作り直せることも見る)、`compare.py` で gen.py の形と比べる。
`python3 compare.py rack` のように部品を指定して比べることもできる。

必要なもの: git, bun, python3, solidcraft-cli。確かめたのは solidcraft-cli 0.54.1 (Docker の環境は 0.53.0 で、まだ試していない)。
コマンドの型 (`cargo xtask typescript` で作る) は SolidCraft のリポジトリ全体の Rust ビルドが要るので、
`setup.sh` は代わりに緩い型を置く。各部品の要素の型はパッケージ自身が持っているので、そちらは確かめられる。

gen.py の `P` を変えたら `params.ts` も合わせる。合わせ忘れると `compare.py` の既定値の組が違いを見つける。

## gen.py と違う書き方をしたところ

TSX のパッケージにまだ無いものは、同じ形になる別の書き方にした。フィーチャーの数は gen.py の倍くらいになる。

| gen.py | TSX |
|---|---|
| `direction: symmetric` の押し出し (タブ、フック) | 面を `x = -幅/2` に置いて幅だけ押し出す |
| `through_all` の切り取り (キーホール) | Y=20 から 30 押し出して、部品全体を貫く |
| L 字の溝を縦と横の slot で切る | 縦と横の長方形と、端の円 2 つに分ける (下の不具合) |
| ラックの楕円の背板 (`sketch.slot.overall`) | 長方形と上下の円をつなぐ (縦の slot は書けない。角の丸めを幅の半分にした `roundedRect` は、幅を変えると形が崩れる) |
| U 字フックの角を、角ごとに違う半径でスケッチで丸める | 多角形のまま押し出し、Y 向きの角を角ごとに 3D で丸める (同じ形になる) |
| 前の縁を 1 か所選んで、接線でつながる輪郭全体を丸める (フィレットの既定) | パッケージは選んだ辺だけを丸めるので、前の面の辺をすべて選ぶ (`edges.max("y")`) |
| Y 向きの円柱 (ピン、出っ張り、軸、円板) を `axis: "Y"` で | Z 向きの円柱を `<rotate x={-90}>` で倒す (Move と Combine のフィーチャーが増える) |
| ピンの頭の丸めを座標で選ぶ | 頭の前の円を箱で囲んで選ぶ (`edges.within`、下の不具合) |

TSX の `plane="XZ"` はスケッチの y が +Z で、押し出しは -Y に向かう (gen.py の XZ はスケッチの y が -Z、押し出しは +Y)。

## 見つけた不具合と限界

- `edges.circles()` と `edges.radius()` が完全な円 (円柱の端の円) を拾わない。
  `model.edges` が円の長さを 2πr より 0.1〜0.6 % 短く返す (半径 6 の円で 37.66、2πr は 37.70) のに、
  パッケージは長さが 2πr と 1e-4 の割合で一致するかで円かどうかを決めているため。Z 向きの円柱 1 本でも起きる。
- `<slot>` の位置がパラメータにつながると作れない。パッケージは位置を式で渡すが、
  `sketch.slot.center_to_center` の `p0`/`p1` は式を受けない (`p0 must be a point [x, y]`)。縦にも向けられない (2D の形を回せない)。
- `.sc` でパラメータを変えたとき、形のつながり方が変わる値では、フィレットが覚えている辺を見失って作れなくなる。
  例: 繋ぎの `tab_w` を背板の幅 (`plate_w`) と同じにすると、タブと背板の側面がつながり、タブの角の丸めが止まる。
  gen.py は毎回ゼロから作るので、この問題は起きない。
- 関数 (`<Pins>` など) や `.map` が return する一番外の要素は、フィーチャーの名前の行が呼んだ側を指す
  (例: `Fillet params.ts:103`)。Bun がその要素には位置を渡さず、パッケージがスタックから呼んだ側を拾うため。形には関係しない。

## 他のモデル

octopus-hook と platycerium-mount は、パッケージに無い操作を使うので、今は TSX で同じ形に書けない。
パッケージには、SolidCraft のコマンドをそのまま書く逃げ道も無い。

| モデル | 使っていて TSX に無いもの |
|---|---|
| octopus-hook (hook、body、base) | スケッチの円弧 (`sketch.arc.center_point`: フックの S 字の道筋、回転体の断面)、パイプ (`solid.pipe`: フックと足を道筋に沿って作る)、ねじ (`solid.thread`: 軸と base) |
| platycerium-mount | 楕円 (`sketch.ellipse`: 盾の輪郭)、セルの格子 (`solid.cell_grid`: 六角の穴)、ボディの分割 (`solid.split_body`: 4 枚に分ける) |

platycerium-mount は gen.py がもともと SolidCraft のパラメータと式で書いていて、`.sc` でパラメータを変えると形が追従する。
