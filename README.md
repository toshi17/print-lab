# print-lab

家で使う小物を 3D プリンタで作って、試しながら改良していくリポジトリ。
1 つのモデルを 1 つのフォルダにまとめる。

| モデル | 説明 | プレビュー |
|---|---|---|
| [slipper-rack](slipper-rack/) | 洗面台の扉の取っ手に掛けるスリッパラック。ラックをつないで縦に増やせる | [SolidCraft Web で開く](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fslipper-rack%2Fdesigns%2Fassembly.sc) |
| [platycerium-mount](platycerium-mount/) | ビカクシダを壁に掛けるゴシックの盾の着生板。鋲を打った枠とシダの彫り込み。4 枚に分けて刷り、裏の十字の板でつなぐ (PETG) | [SolidCraft Web で開く](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Fplatycerium-mount%2Fdesigns%2Fmount.sc) |
| [octopus-hook](octopus-hook/) | ハンガーパイプに掛けて、4 本の足にバッグや帽子、ベルトを掛けるタコ足フック。足が回り、下に連結できる。3 つの部品をサポートなしで刷り、ネジでつなぐ | [SolidCraft Web で開く](https://solidcraft.io/app/?open=https%3A%2F%2Fraw.githubusercontent.com%2Ftoshi17%2Fprint-lab%2Fmain%2Foctopus-hook%2Fdesigns%2Fassembly.sc) |

## フォルダの中身

```
<モデル>/
├── README.md     使い方、寸法、印刷設定
├── gen.py        形を生成するスクリプト (寸法を変えて作り直せる)
├── build.sh      gen.py から designs/ と print/ を作り直す
├── check.py      組んだ状態や使う途中の当たりを確かめる (あれば)
├── strength.py   弱いところの強さを見積もる (あれば)
├── scripts/      SolidCraft のコマンドスクリプト (gen.py が書く)
├── designs/      SolidCraft の設計ファイル (.sc)
├── print/        印刷用 (.3mf は刷る向きでベッドの真ん中、.step は他の CAD へ)
│   ├── slice.json        部品ごとのスライスの設定 (サポートの有無)
│   └── sliced/           Bambu Studio でスライス済み (そのままプリンタへ送れる)
└── images/       プレビュー画像
```

## プレビュー

`designs/` の `.sc` は [SolidCraft](https://github.com/tangency-labs/solidcraft) の Web 版で開ける。
各 README のリンクを押すと、ブラウザで形と作り方の履歴 (タイムライン) が開く。
リンクは `https://solidcraft.io/app/?open=<.sc の raw URL を URL エンコードしたもの>` の形。

## スライス

`tools/slice.py <モデル>` が Bambu Studio の CLI で `print/*.3mf` をスライスする
(A1 mini 0.4 mm ノズル、0.20mm Standard、Bambu PLA Basic)。結果は `print/sliced/` と `print/slice_result.json`。
フィラメントやプロセスの値は `print/slice.json` の `filament` と `process` で部品ごとに、`_default` でモデル全体に変えられる。

## Docker で作り直す

Docker で SolidCraft CLI 0.53.0 と Bambu Studio 2.9.2.62 を使う。
SolidCraft CLI は `octopus-hook` のカスタムねじを再生成できるバージョンに固定している。
この環境は Linux x86-64 の CLI 用。ARM のホストでは amd64 のエミュレーションが必要。

Dev Containers に対応するエディターでは、このリポジトリをコンテナで開き、
端末で `bash slipper-rack/build.sh` を実行する。

Docker CLI からは、リポジトリのルートで次を実行する。

```sh
docker build --platform linux/amd64 -t print-lab .devcontainer
docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" \
  --mount "type=bind,source=$PWD,target=/workspace/print-lab" \
  print-lab bash slipper-rack/build.sh
```

生成物はホスト側のモデルフォルダに書き出される。
スライスだけやり直す場合は、最後のコマンドを `python3 tools/slice.py slipper-rack` に変える。
rootless Docker でマウント先への書き込みが拒否される場合は、`--user` の指定を外す。
Codex Cloud など、プロキシの CA が必要な環境では、ビルド時に信頼済みの CA バンドルを渡す。

```sh
docker build --platform linux/amd64 \
  --secret id=build_ca,src=/etc/ssl/certs/ca-certificates.crt \
  -t print-lab .devcontainer
```

## プリンタ

Bambu Lab A1 mini (造形サイズ 180 x 180 x 180 mm)。1 部品は各辺 175 mm 以内にする。
