#!/usr/bin/env bash
# <部品>.tsx から <部品>.sc を作り、gen.py の同じ部品と同じ形か確かめる。
# 必要なもの: git, bun, python3, solidcraft-cli
set -euo pipefail
cd "$(dirname "$0")"
bash setup.sh
export SOLIDCRAFT_CLI="${SOLIDCRAFT_CLI:-$(command -v solidcraft-cli)}"
bunx tsc --noEmit                  # 要素やプロパティの名前と型
for part in hanger spacer rack link; do
  bunx solidcraft-ts build "$part.tsx" -o "$part.sc"
done
python3 compare.py
