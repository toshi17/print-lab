# CLAUDE.md

3D プリントするモデルを、1 つのモデル 1 フォルダで置く (構成は README の「フォルダの中身」)。

- ユーザーへの返答は日本語で書く。

- プリンタは Bambu Lab A1 mini。造形サイズは 180 x 180 x 180 mm なので、1 部品は各辺 175 mm 以内にする。
- モデリングは SolidCraft (MCP の solidcraft、または solidcraft-cli) で行う。形は各モデルの `gen.py` が SolidCraft のコマンドスクリプトとして生成し、`build.sh` で `designs/` (.sc) と `print/` (.3mf, .step) を作り直す。`.sc` や `.3mf` を手で編集しない。
- 寸法を変えたら、`solidcraft-cli eval` で体積と外形を、`check.py` があればそれで組んだ状態と使う途中の当たりを確かめてから commit する。
- 形を変えたら `images/` のプレビュー画像を撮り直す (`solidcraft-cli snapshot --no-grid --no-axes`)。
- 荷重のかかるものは `strength.py` で弱いところの応力を見積もる。PLA は層をはがす向きに弱いので、刷る向きも合わせて決める。
- `bambu-studio` があれば `tools/slice.py <モデル>` でスライスし、`print/sliced/` と印刷時間・重さを更新する。
- README の SolidCraft Web のリンクは `https://solidcraft.io/app/?open=` に、main の raw URL を URL エンコードして付ける。
- PR の本文には「SolidCraft Web で確認する」の節を設け、変えたモデルの `designs/*.sc` を開くリンクを部品ごと (組んだ状態があればそれも) に貼る。
  merge 前は main に `.sc` がないので、リンクには作業の branch の raw URL (`https://raw.githubusercontent.com/toshi17/print-lab/<branch>/<モデル>/designs/<部品>.sc`) を URL エンコードして使う。
  貼る前に、その raw URL が push 済みで開けること (HTTP 200) を確かめる。

## 新しいモデル

- 作業はこの repository の `<モデル>/` で始め、`/home/user/designs` などの外に置かない。cloud の container は消えるので、外に置いたものは残らない。
- 形を MCP の solidcraft で試してもよいが、残すのは `gen.py` が生成するスクリプトにする。`build.sh` で作り直した `designs/*.sc` の体積が、試した形の体積と一致することを `solidcraft-cli eval` で確かめる。
- ユーザーの設計メモにある決めごとと、それを変えたところと理由は、そのモデルの README (`readme.py` が書く) に残す。
- `build.sh`、`images.py`、`readme.py` は既存のモデルにならって作る。

## スライス

- スライスは `tools/slice.py` だけで行う。`bambu-studio` にシステムのプリセットの JSON を直接渡すと、フィラメントの値が PLA の既定値になる。G-code の header にはフィラメントの名前が残るので、それを見ても気づけない。
- PLA 以外で刷るモデルは、`print/slice.json` の `_default` に `filament` と、そのフィラメントで使えるプレート (`process` の `curr_bed_type`、PETG なら `Textured PEI Plate`) を書く。壁の数や充填もここで変える。
- 印刷時間と重さは `print/slice_result.json` の値を使う。G-code の header の値を手で読まない。
