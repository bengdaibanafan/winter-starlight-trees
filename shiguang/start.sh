#!/usr/bin/env bash
# 启动本地服务器并打开浏览器
set -e
cd "$(dirname "$0")"

if command -v node >/dev/null 2>&1; then
  node scripts/serve.mjs &
  SERVER_PID=$!
else
  python3 -m http.server 5173 &
  SERVER_PID=$!
fi

trap 'kill $SERVER_PID 2>/dev/null' EXIT
sleep 1

if command -v open >/dev/null 2>&1; then
  open http://localhost:5173
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open http://localhost:5173
else
  echo "请手动打开 http://localhost:5173"
fi

wait $SERVER_PID
