#!/usr/bin/env bash
# gen.py から SolidCraft のスクリプトを作り、設計ファイル (.sc) と印刷用ファイル (.3mf, .step) を作り直す。
# 必要なもの: python3, solidcraft-cli (https://github.com/tangency-labs/solidcraft)
set -euo pipefail
cd "$(dirname "$0")"
python3 gen.py scripts
for part in hanger spacer rack link link_short rack_tilted rack_tilted_10 tip_caps_30 tip_caps_30_upright lift_clip spacer_lock spacer_key; do
  solidcraft-cli run "scripts/$part.json" --save "designs/$part.sc" --out "print/$part.step" --quiet
  # 印刷用の 3MF は刷る向きで書き出す (hanger と rack は横に寝かせる: gen.py の print_pose)
  solidcraft-cli run "scripts/${part}_print.json" --in "designs/$part.sc" --out "print/$part.3mf" --quiet
done
solidcraft-cli run scripts/spacer_lock_kit_print.json --out print/spacer_lock_kit.3mf --quiet
solidcraft-cli run scripts/assembly.json --save designs/assembly.sc --quiet
solidcraft-cli run scripts/assembly_short.json --save designs/assembly_short.sc --quiet
solidcraft-cli run scripts/assembly_tilted.json --save designs/assembly_tilted.sc --quiet
solidcraft-cli run scripts/assembly_tilted_10.json --save designs/assembly_tilted_10.sc --quiet
solidcraft-cli run scripts/rack_tilted_10_caps.json --save designs/rack_tilted_10_caps.sc --quiet
solidcraft-cli run scripts/rack_tilted_10_caps_upright.json --save designs/rack_tilted_10_caps_upright.sc --quiet
solidcraft-cli run scripts/hanger_with_lift_clip.json --save designs/hanger_with_lift_clip.sc --quiet
solidcraft-cli run scripts/hanger_with_spacer_lock.json --save designs/hanger_with_spacer_lock.sc --quiet
python3 strength.py   # 弱いところの余裕が 1.5 倍を切ったら止まる
if command -v bambu-studio >/dev/null; then python3 ../tools/slice.py .; else echo "bambu-studio がないのでスライスは飛ばす"; fi
python3 images.py
python3 readme.py
