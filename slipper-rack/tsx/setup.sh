#!/usr/bin/env bash
# SolidCraft の TypeScript パッケージ (npm 未公開) を、決めた commit から .solidcraft/ に取ってきて入れる。
# 必要なもの: git, bun
set -euo pipefail
cd "$(dirname "$0")"
REV=30c5fc0f61426e565366451e66104ea55c285881   # tangency-labs/solidcraft の main (2026-12-04)
if [ "$(git -C .solidcraft rev-parse HEAD 2>/dev/null)" != "$REV" ]; then
  rm -rf .solidcraft
  git init -q .solidcraft
  git -C .solidcraft remote add origin https://github.com/tangency-labs/solidcraft
  git -C .solidcraft sparse-checkout set typescript
  git -C .solidcraft fetch -q --depth 1 --filter=blob:none origin "$REV"
  git -C .solidcraft checkout -q FETCH_HEAD
fi
# 型の生成 (cargo xtask typescript) には SolidCraft のリポジトリ全体の Rust ビルドが要るので、
# 無いときは緩い型を置く。link.tsx の要素の型はパッケージ自身が持っているので、そちらは検査される。
# VERSION "0" は生成した型が無いのと同じ扱い (cli.ts の packageVersion) で、動きは変わらない。
gen=.solidcraft/typescript/src/generated/commands.ts
if [ ! -f "$gen" ]; then
  mkdir -p "$(dirname "$gen")"
  cat > "$gen" <<'TS'
// setup.sh が置いた代わりの型。cargo xtask typescript で作ったものがあればそちらを使う。
export const VERSION = "0";
export type CommandId = string;
export type CommandParams = Record<string, Record<string, unknown>>;
TS
fi
bun install
