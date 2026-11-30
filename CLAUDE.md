# CLAUDE.md

3D プリントするモデルを、1 つのモデル 1 フォルダで置く (構成は README の「フォルダの中身」)。

- プリンタは Bambu Lab A1 mini。造形サイズは 180 x 180 x 180 mm なので、1 部品は各辺 175 mm 以内にする。
- モデリングは SolidCraft (MCP の solidcraft、または solidcraft-cli) で行う。形は各モデルの `gen.py` が SolidCraft のコマンドスクリプトとして生成し、`build.sh` で `designs/` (.sc) と `print/` (.3mf, .step) を作り直す。`.sc` や `.3mf` を手で編集しない。
- 寸法を変えたら、`solidcraft-cli eval` で体積と外形を、`check.py` があればそれで組んだ状態と使う途中の当たりを確かめてから commit する。
- 形を変えたら `images/` のプレビュー画像を撮り直す (`solidcraft-cli snapshot --no-grid --no-axes`)。
- 荷重のかかるものは `strength.py` で弱いところの応力を見積もる。PLA は層をはがす向きに弱いので、刷る向きも合わせて決める。
- `bambu-studio` があれば `tools/slice.py <モデル>` でスライスし、`print/sliced/` と印刷時間・重さを更新する。
- README の SolidCraft Web のリンクは `https://solidcraft.io/app/?open=` に、main の raw URL を URL エンコードして付ける。
