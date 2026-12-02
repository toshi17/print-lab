#!/usr/bin/env bash
# gen.py から SolidCraft のスクリプトを作り、設計ファイル (.sc) と印刷用ファイル (.3mf, .step) を作り直す。
# 必要なもの: python3, solidcraft-cli (https://github.com/tangency-labs/solidcraft)
set -euo pipefail
cd "$(dirname "$0")"
python3 gen.py scripts
solidcraft-cli run scripts/mount.json --save designs/mount.sc --out print/mount.step --quiet
# 印刷用の 3MF は部品ごとに、刷る向きでベッドの真ん中に置いて書き出す (gen.py の print_pose)。置き方は部品の外形から決める
solidcraft-cli eval designs/mount.sc --quiet --json-out scripts/bodies.json
python3 gen.py print scripts scripts/bodies.json
for part in plate_tr plate_tl plate_br plate_bl cross hanger frame_a frame_b pins snap_test; do
  solidcraft-cli run "scripts/${part}_print.json" --in designs/mount.sc --quiet
done
if command -v bambu-studio >/dev/null; then python3 ../tools/slice.py .; else echo "bambu-studio がないのでスライスは飛ばす"; fi
python3 images.py
python3 readme.py
