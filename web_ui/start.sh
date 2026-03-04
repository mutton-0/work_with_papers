#!/bin/bash
# start.sh
# 启动VLA论文分析平台Web UI

set -e

PORT="${1:-8502}"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 启动VLA论文分析平台"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  端口: $PORT"
echo "  地址: http://localhost:$PORT"
echo "  外部访问: http://$(hostname -I | awk '{print $1}'):$PORT"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 检查依赖
if ! command -v streamlit &> /dev/null; then
    echo "⚠️  未安装streamlit，正在安装..."
    pip3 install -r web_ui/requirements.txt
fi

# 启动
cd "$(dirname "$0")/.." || exit 1

streamlit run web_ui/app.py \
    --server.port "$PORT" \
    --server.address 0.0.0.0 \
    --server.headless true \
    --browser.gatherUsageStats false
