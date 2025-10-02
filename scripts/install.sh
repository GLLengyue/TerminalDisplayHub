#!/bin/bash
# TUI Display System 安装脚本
# 适用于 ARM Linux 系统

set -e

echo "=================================="
echo "  TUI Display System 安装脚本"
echo "=================================="
echo

# 检查Python版本
echo "🔍 检查Python环境..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安装，请先安装Python3"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ 找到Python版本: $PYTHON_VERSION"

# 检查pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 未安装，请先安装pip3"
    exit 1
fi

echo "✅ pip3 已安装"

# 创建虚拟环境（可选）
read -p "是否创建虚拟环境？(y/n): " create_venv
if [[ $create_venv == "y" || $create_venv == "Y" ]]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✅ 虚拟环境已激活"
fi

# 升级pip
echo "⬆️  升级pip..."
pip3 install --upgrade pip

# 安装依赖
echo "📦 安装项目依赖..."
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
    echo "✅ 依赖安装完成"
else
    echo "❌ requirements.txt 文件不存在"
    exit 1
fi

# 检查配置文件
if [ ! -f "config.yaml" ]; then
    echo "⚠️  配置文件不存在，将创建默认配置"
    cp config.yaml.example config.yaml 2>/dev/null || echo "请手动创建config.yaml文件"
fi

# 创建systemd服务文件（可选）
read -p "是否创建systemd服务？(y/n): " create_service
if [[ $create_service == "y" || $create_service == "Y" ]]; then
    CURRENT_DIR=$(pwd)
    PYTHON_PATH=$(which python3)
    
    cat > tui-display.service << EOF
[Unit]
Description=TUI Display System
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$CURRENT_DIR
ExecStart=$PYTHON_PATH run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

    echo "📝 systemd服务文件已创建: tui-display.service"
    echo "   要安装服务，请运行:"
    echo "   sudo cp tui-display.service /etc/systemd/system/"
    echo "   sudo systemctl enable tui-display"
    echo "   sudo systemctl start tui-display"
fi

# 设置权限
chmod +x run.py
chmod +x scripts/*.sh 2>/dev/null || true

echo
echo "🎉 安装完成！"
echo
echo "使用方法:"
echo "  直接运行: python3 run.py"
echo "  或者:     ./run.py"
echo
echo "配置文件: config.yaml"
echo "日志文件: display_app.log"
echo
echo "如需帮助，请查看README.md文档"