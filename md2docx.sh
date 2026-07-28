#!/bin/zsh
# md 一键转 docx：./md2docx.sh plan.md [more.md ...]
# 输出与输入同目录同名，仅后缀改为 .docx
if [ $# -eq 0 ]; then
  echo "Usage: $0 <file.md> [file2.md ...]"
  exit 1
fi
for f in "$@"; do
  out="${f%.md}.docx"
  pandoc "$f" -o "$out" && echo "OK: $out"
done
