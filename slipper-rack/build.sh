#!/usr/bin/env bash
# gen.py から SolidCraft のスクリプトを作り、設計ファイル (.sc) と印刷用ファイル (.3mf, .step) を作り直す。
# 必要なもの: python3, solidcraft-cli (https://github.com/tangency-labs/solidcraft)
set -euo pipefail
cd "$(dirname "$0")"
python3 gen.py scripts
for part in hanger rack link; do
  solidcraft-cli run "scripts/$part.json" --save "designs/$part.sc" --out "print/$part.3mf" --out "print/$part.step" --quiet
done
solidcraft-cli run scripts/assembly.json --save designs/assembly.sc --quiet
python3 images.py
python3 readme.py
