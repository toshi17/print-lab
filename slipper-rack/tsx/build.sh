#!/usr/bin/env bash
# link.tsx から link.sc を作り、gen.py の link と同じ形か確かめる。
# 必要なもの: git, bun, python3, solidcraft-cli
set -euo pipefail
cd "$(dirname "$0")"
bash setup.sh
export SOLIDCRAFT_CLI="${SOLIDCRAFT_CLI:-$(command -v solidcraft-cli)}"
bunx tsc --noEmit                  # 要素やプロパティの名前と型
bunx solidcraft-ts build link.tsx -o link.sc
python3 compare.py
