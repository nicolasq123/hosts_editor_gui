@echo off
chcp 65001 >nul
title Hosts编辑器打包脚本

echo Hosts文件快速编辑器 - 打包脚本
echo ================================

:: 检查Python是否安装
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo 错误: 未找到Python，请先安装Python
    pause
    exit /b 1
)

:: 检查PyInstaller是否安装
python -c "import PyInstaller" >nul 2>&1
if %errorLevel% neq 0 (
    echo 正在安装PyInstaller...
    pip install pyinstaller
    if %errorLevel% neq 0 (
        echo 安装PyInstaller失败，请手动安装: pip install pyinstaller
        pause
        exit /b 1
    )
)

:: 创建dist目录
if not exist dist mkdir dist

echo 开始打包...
echo 目标平台: Windows

:: 使用spec文件打包
pyinstaller --clean hosts_editor.spec

if %errorLevel% equ 0 (
    echo.
    echo ✅ 打包成功！
    echo 可执行文件位置: dist\HostsEditor.exe
    echo.
    echo 使用方法:
    echo 右键点击 HostsEditor.exe，选择"以管理员身份运行"
    echo.
    
    :: 复制到当前目录
    copy "dist\HostsEditor.exe" "hosts_editor.exe" >nul
    echo 已复制到当前目录: hosts_editor.exe
    
) else (
    echo ❌ 打包失败！
    pause
    exit /b 1
)

pause
