#!/bin/bash
# Hosts编辑器启动脚本

echo "Hosts文件快速编辑器 - GUI版本"
echo "================================"

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3，请先安装Python"
    exit 1
fi

# 检查PyQt5是否安装
if ! python3 -c "import PyQt5" &> /dev/null; then
    echo "错误: 未找到PyQt5，正在安装..."
    pip3 install PyQt5
    if [ $? -ne 0 ]; then
        echo "安装PyQt5失败，请手动安装: pip3 install PyQt5"
        exit 1
    fi
fi

# 检查权限
if [ "$EUID" -ne 0 ]; then
    echo "警告: 需要root权限才能修改hosts文件"
    echo "请使用: sudo $0"
    echo ""
    echo "或者直接运行: sudo python3 hosts_editor_gui.py"
    exit 1
fi

echo "启动GUI程序..."
python3 hosts_editor_gui.py
