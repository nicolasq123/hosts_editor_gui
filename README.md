# Hosts文件快速编辑器 - 跨平台GUI版本

一个功能强大的跨平台hosts文件编辑器，支持Windows、Linux和macOS系统。

## 功能特性

### 🖥️ 跨平台支持
- **Windows**: 支持Windows 10/11
- **Linux**: 支持Ubuntu 等主流发行版
- **macOS**: 支持macOS

### 📋 核心功能
- **查看hosts内容**: 实时显示当前hosts文件内容
- **编辑条目**: 修改现有hosts条目
- **备份恢复**: 自动备份和从备份恢复


## 安装说明

### 1. 安装Python
确保您的系统已安装Python 3.6或更高版本。

### 2. 安装依赖
```bash
pip install -r requirements.txt
or
uv pip install -r requirements.txt
```

或者直接安装PyQt5：
```bash
pip install PyQt5
```

### 3. 运行程序
```bash
python hosts_editor_gui.py
```

### 4. 打包
```bash 
## Linux
bash ./build.sh 

## Windows
build.bat

## Mac
bash ./build_macos.sh 
```


## 使用说明

### 权限要求
- **Windows**: 需要以管理员身份运行
- **Linux/macOS**: 需要root权限或使用sudo运行


**注意**: 修改hosts文件可能影响网络访问，请谨慎操作并做好备份。


## screenshot
![screenshot](img/view.png)
![screenshot](img/backup.png)
![screenshot](img/edit.png)