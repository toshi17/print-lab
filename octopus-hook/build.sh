#!/usr/bin/env bash
# gen.py から SolidCraft のスクリプトを作り、設計ファイル (.sc) と印刷用ファイル (.3mf, .step) を作り直す。
# 必要なもの: python3, solidcraft-cli (https://github.com/tangency-labs/solidcraft)
set -euo pipefail
cd "$(dirname "$0")"
python3 gen.py scripts
for part in hook hook_bar body base; do
  solidcraft-cli run "scripts/$part.json" --save "designs/$part.sc" --out "print/$part.step" --quiet
  # 印刷用の 3MF は刷る向きで書き出す (hook と hook_bar は寝かせる、body は足を下、base は輪を下: gen.py の print_pose)
  solidcraft-cli run "scripts/${part}_print.json" --in "designs/$part.sc" --out "print/$part.3mf" --quiet
done
solidcraft-cli run scripts/assembly.json --save designs/assembly.sc --quiet
solidcraft-cli run scripts/assembly_bar.json --save designs/assembly_bar.sc --quiet
# 1 枚のプレートにまとめた 3MF (フック、胴、base を刷る向きで並べる): plate は丸いフック、plate_bar は角棒用のフック
solidcraft-cli run scripts/plate_print.json --in designs/assembly.sc --out print/plate.3mf --quiet
solidcraft-cli run scripts/plate_bar_print.json --in designs/assembly_bar.sc --out print/plate_bar.3mf --quiet
python3 check.py      # 組んだ状態の当たり (軸と筒の穴、胴とつば、ネジの山) と、角棒に掛ける途中の当たり
python3 strength.py   # 弱いところの余裕が 1.5 倍を切ったら止まる
if command -v bambu-studio >/dev/null; then python3 ../tools/slice.py .; else echo "bambu-studio がないのでスライスは飛ばす"; fi
python3 images.py
python3 readme.py
