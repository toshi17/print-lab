#!/usr/bin/env bash
# gen.py から SolidCraft のスクリプトを作り、設計ファイル (.sc) と印刷用ファイル (.3mf, .step) を作り直す。
# 必要なもの: python3, solidcraft-cli (https://github.com/tangency-labs/solidcraft)
set -euo pipefail
cd "$(dirname "$0")"
python3 gen.py scripts
solidcraft-cli run scripts/octopus-hook.json --save designs/octopus-hook.sc --out print/octopus-hook.step --quiet
# 印刷用の 3MF は、刷る向き (掛けたときと同じ) のままベッドの真ん中に置く。Hook と Body の 2 つの体をはめ込んだまま刷る
solidcraft-cli run scripts/octopus-hook_print.json --in designs/octopus-hook.sc --out print/octopus-hook.3mf --quiet
python3 merge3mf.py print/octopus-hook.3mf octopus-hook   # 2 つの体を 1 つの物体の部品にまとめる (別々だとスライサーが衝突とみなす)
python3 check.py      # 回る部分の隙間
python3 strength.py   # 弱いところの余裕が 1.5 倍を切ったら止まる
if command -v bambu-studio >/dev/null; then python3 ../tools/slice.py . && python3 check_supports.py; else echo "bambu-studio がないのでスライスは飛ばす"; fi
python3 images.py
python3 readme.py
