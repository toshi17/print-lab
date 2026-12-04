# 繋ぎ (link) を TSX で書く試み

スリッパラックの繋ぎ (`link`、L 字のキーホールの版) を、SolidCraft の TypeScript パッケージ (TSX で部品を書く) で書き直したもの。
形は `../gen.py` の `piece("link")` と同じで、`compare.py` がそれを確かめる。
印刷用のファイル (`../designs/`, `../print/`) は今までどおり `../build.sh` (gen.py) が作り、このフォルダは使わない。

[SolidCraft Web で開く](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Ftsx%2Flink.sc)

## 何がうれしいか

- 寸法は `defineParams` のパラメータで書き、計算は gen.py と同じように TS で書ける。
  パラメータに比例する数値は、パッケージが自動で SolidCraft の式 (`neck_d / 2 + clr` など) にする。
  `link.sc` を開いてパラメータを変えると形が追従する (gen.py の版は数値で書かれていて追従しない)。
- 辺を座標でなく、意味で選べる: `edges.parallel("y").and(edges.top())`。
- `tsc` が要素やプロパティの名前と型を確かめる (`<circle dia={...}>` は書いた時点でエラー)。
- タイムラインの各フィーチャーに `Fillet link.tsx:52` のように TSX の行が名前として付く。

## 作り直す

```sh
bash slipper-rack/tsx/build.sh
```

`setup.sh` が SolidCraft の TypeScript パッケージ (npm 未公開) を、決めた commit から `.solidcraft/` に取ってきて入れる。
`build.sh` は型を確かめ、`link.sc` を作り (保存して開き直し、作り直せることも見る)、`compare.py` で gen.py の形と比べる。
`compare.py` はパラメータを変えた 6 通りで、体積、面の数、外形、重心が gen.py と一致することを見る。

必要なもの: git, bun, python3, solidcraft-cli。確かめたのは solidcraft-cli 0.54.1 (Docker の環境は 0.53.0 で、まだ試していない)。
コマンドの型 (`cargo xtask typescript` で作る) は SolidCraft のリポジトリ全体の Rust ビルドが要るので、
`setup.sh` は代わりに緩い型を置く。`link.tsx` の要素の型はパッケージ自身が持っているので、そちらは確かめられる。

## gen.py と違う書き方をしたところ

TSX のパッケージにまだ無いものは、同じ形になる別の書き方にした。フィーチャーの数は gen.py の倍くらいになる。

| gen.py | link.tsx |
|---|---|
| タブを `direction: symmetric` で押し出す | YZ の面を `x = -tab_w/2` に置いて `tab_w` 押し出す |
| キーホールを `through_all` で切る | Y=20 から 30 押し出して、部品全体を貫く |
| L 字の溝を縦と横の slot (`sketch.slot.center_to_center`) で切る | 縦と横の長方形と、端の円 2 つに分ける (下の不具合) |
| Y 向きの円柱 (ピン、出っ張り) を `axis: "Y"` で | Z 向きの円柱を `<rotate x={-90}>` で倒す (Move と Combine のフィーチャーが増える) |
| ピンの頭の丸めを座標で選ぶ | `edges.max("y")` (下の不具合) |

TSX の `plane="XZ"` はスケッチの y が +Z で、押し出しは -Y に向かう (gen.py の XZ はスケッチの y が -Z、押し出しは +Y)。

## 見つけた不具合と限界

- `edges.circles()` と `edges.radius()` が完全な円 (円柱の端の円) を拾わない。
  `model.edges` が円の長さを 2πr より 0.1〜0.6 % 短く返す (半径 6 の円で 37.66、2πr は 37.70) のに、
  パッケージは長さが 2πr と 1e-4 の割合で一致するかで円かどうかを決めているため。Z 向きの円柱 1 本でも起きる。
  ここでは、ピンの頭の円しかない手前の面を `edges.max("y")` で選んでいる。
- `<slot>` の位置がパラメータにつながると作れない。パッケージは位置を式で渡すが、
  `sketch.slot.center_to_center` の `p0`/`p1` は式を受けない (`p0 must be a point [x, y]`)。縦にも向けられない (2D の形を回せない)。
- `link.sc` でパラメータを変えたとき、形のつながり方が変わる値では、フィレットが覚えている辺を見失って作れなくなる。
  例: `tab_w` を背板の幅 (`plate_w`) と同じにすると、タブと背板の側面がつながり、タブの角の丸めが止まる。
  gen.py は毎回ゼロから作るので、この問題は起きない。
