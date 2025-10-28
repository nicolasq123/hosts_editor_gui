#!/bin/bash
# Hosts编辑器打包脚本

echo "Hosts文件快速编辑器 - 打包脚本"
echo "================================"

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3，请先安装Python"
    exit 1
fi

# 检查PyInstaller是否安装
if ! python3 -c "import PyInstaller" &> /dev/null; then
    echo "正在安装PyInstaller..."
    pip3 install pyinstaller
    if [ $? -ne 0 ]; then
        echo "安装PyInstaller失败，请手动安装: pip3 install pyinstaller"
        exit 1
    fi
fi

# 创建dist目录
mkdir -p dist

echo "开始打包..."
echo "目标平台: $(uname -s)"

# 使用spec文件打包
pyinstaller --clean hosts_editor.spec

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 打包成功！"
    echo "可执行文件位置: dist/HostsEditor"
    echo ""
    echo "使用方法:"
    echo "sudo ./dist/HostsEditor"
    echo ""
    
    # 复制到当前目录
    cp dist/HostsEditor ./hosts_editor
    chmod +x ./hosts_editor
    echo "已复制到当前目录: ./hosts_editor"
    
else
    echo "❌ 打包失败！"
    exit 1
fi
