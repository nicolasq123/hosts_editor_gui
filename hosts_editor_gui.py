#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hosts文件快速编辑器 - GUI版本
支持 Windows, Linux, macOS
使用 PyQt5 实现跨平台图形界面
"""

import sys
import os
import platform
import subprocess
import shutil
from datetime import datetime
from pathlib import Path

try:
    from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                                QHBoxLayout, QGridLayout, QLabel, QLineEdit, 
                                QPushButton, QTextEdit, QTableWidget, QTableWidgetItem,
                                QTabWidget, QMessageBox, QFileDialog, QInputDialog,
                                QComboBox, QCheckBox, QGroupBox, QSplitter, QFrame,
                                QHeaderView, QAbstractItemView, QMenu, QAction)
    from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
    from PyQt5.QtGui import QFont, QIcon, QPalette, QColor
except ImportError:
    print("错误: 需要安装 PyQt5")
    print("请运行: pip install PyQt5")
    sys.exit(1)


class HostsManager:
    """Hosts文件管理器"""
    
    def __init__(self):
        self.system = platform.system()
        self.hosts_file = self._get_hosts_path()
        
    def _get_hosts_path(self):
        """获取不同系统的hosts文件路径"""
        if self.system == "Windows":
            return r"C:\Windows\System32\drivers\etc\hosts"
        else:  # Linux, macOS
            return "/etc/hosts"
    
    # def _get_hosts_path_dir(self):
    #     """获取不同系统的hosts文件路径"""
    #     if self.system == "Windows":
    #         return r"C:\Windows\System32\drivers\etc\"
    #     else:  # Linux, macOS
    #         return "/etc/"
    
    def is_admin(self):
        """检查是否有管理员权限"""
        try:
            if self.system == "Windows":
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin()
            else:
                return os.geteuid() == 0
        except:
            return False
    
    def read_hosts(self):
        """读取hosts文件内容"""
        try:
            with open(self.hosts_file, 'r', encoding='utf-8') as f:
                return f.readlines()
        except Exception as e:
            return [f"# 读取错误: {str(e)}\n"]
    
    def write_hosts(self, content):
        """写入hosts文件"""
        try:
            with open(self.hosts_file, 'w', encoding='utf-8') as f:
                f.writelines(content)
            return True
        except Exception as e:
            raise Exception(f"写入失败: {str(e)}")
    
    def backup_hosts(self, backup_path=None):
        """备份hosts文件"""
        if not backup_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"hosts_backup_{timestamp}.txt"
            # backup_path = os.path.join(self._get_hosts_path_dir(), backup_path)

        return backup_path
    
    def parse_hosts(self, lines):
        """解析hosts文件内容"""
        entries = []
        comments = []
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line or line.startswith('#'):
                comments.append((i, line))
            else:
                parts = line.split()
                if len(parts) >= 2:
                    ip = parts[0]
                    domains = parts[1:]
                    entries.append((i, ip, domains, line))
        
        return entries, comments


class HostsEditorGUI(QMainWindow):
    """Hosts编辑器主窗口"""
    
    def __init__(self):
        super().__init__()
        self.hosts_manager = HostsManager()
        self.current_content = []
        self.init_ui()
        self.load_hosts()
        
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("Hosts文件快速编辑器 - 跨平台版")
        self.setGeometry(100, 100, 1000, 700)
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QTabWidget::pane {
                border: 1px solid #c0c0c0;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #e0e0e0;
                padding: 8px 16px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: white;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
            QLineEdit, QTextEdit {
                border: 1px solid #ccc;
                border-radius: 4px;
                padding: 4px;
            }
            QTableWidget {
                gridline-color: #ddd;
                background-color: white;
                alternate-background-color: #f9f9f9;
            }
            QHeaderView::section {
                background-color: #e0e0e0;
                padding: 4px;
                border: 1px solid #ccc;
            }
        """)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 创建标签页
        self.tab_widget = QTabWidget()
        main_layout.addWidget(self.tab_widget)
        
        # 创建各个标签页
        self.create_view_tab()
        self.create_edit_tab()
        # self.create_quick_add_tab()  # 暂时注释掉快速添加标签页
        self.create_backup_tab()
        
        # 创建状态栏
        self.statusBar().showMessage("就绪")
        
        # 检查权限
        if not self.hosts_manager.is_admin():
            QMessageBox.warning(self, "Warning: ", 
                              "需要管理员权限才能修改hosts文件！\n"
                              "请以管理员身份运行此程序。程序即将退出")
            sys.exit(1)

    def create_view_tab(self):
        """创建查看标签页"""
        view_widget = QWidget()
        layout = QVBoxLayout(view_widget)
        
        # 工具栏
        toolbar_layout = QHBoxLayout()
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.clicked.connect(self.load_hosts)
        toolbar_layout.addWidget(self.refresh_btn)
        
        self.open_file_btn = QPushButton("打开文件")
        self.open_file_btn.clicked.connect(self.open_hosts_file)
        toolbar_layout.addWidget(self.open_file_btn)
        
        toolbar_layout.addStretch()
        
        layout.addLayout(toolbar_layout)
        
        # 内容显示
        self.content_text = QTextEdit()
        self.content_text.setReadOnly(True)
        self.content_text.setFont(QFont("Consolas", 10))
        layout.addWidget(self.content_text)
        
        self.tab_widget.addTab(view_widget, "查看")
    
    def create_edit_tab(self):
        """创建编辑标签页"""
        edit_widget = QWidget()
        layout = QVBoxLayout(edit_widget)
        
        # 添加新条目
        add_group = QGroupBox("添加新条目")
        add_layout = QGridLayout(add_group)
        
        add_layout.addWidget(QLabel("IP地址:"), 0, 0)
        self.ip_input = QLineEdit()
        self.ip_input.setPlaceholderText("例如: 127.0.0.1")
        add_layout.addWidget(self.ip_input, 0, 1)
        
        add_layout.addWidget(QLabel("域名:"), 1, 0)
        self.domain_input = QLineEdit()
        self.domain_input.setPlaceholderText("例如: localhost")
        add_layout.addWidget(self.domain_input, 1, 1)
        
        add_layout.addWidget(QLabel("别名:"), 2, 0)
        self.alias_input = QLineEdit()
        self.alias_input.setPlaceholderText("可选，多个用空格分隔")
        add_layout.addWidget(self.alias_input, 2, 1)
        
        self.add_btn = QPushButton("添加")
        self.add_btn.clicked.connect(self.add_entry)
        add_layout.addWidget(self.add_btn, 3, 1)
        
        layout.addWidget(add_group)
        
        # 条目列表
        list_group = QGroupBox("当前条目")
        list_layout = QVBoxLayout(list_group)
        
        # 工具栏
        list_toolbar = QHBoxLayout()
        
        self.delete_btn = QPushButton("删除选中")
        self.delete_btn.clicked.connect(self.delete_selected)
        self.delete_btn.setEnabled(False)
        list_toolbar.addWidget(self.delete_btn)
        
        self.edit_btn = QPushButton("编辑选中")
        self.edit_btn.clicked.connect(self.edit_selected)
        self.edit_btn.setEnabled(False)
        list_toolbar.addWidget(self.edit_btn)
        
        list_toolbar.addStretch()
        
        list_layout.addLayout(list_toolbar)
        
        # 表格
        self.entries_table = QTableWidget()
        self.entries_table.setColumnCount(3)
        self.entries_table.setHorizontalHeaderLabels(["IP地址", "域名", "别名"])
        self.entries_table.horizontalHeader().setStretchLastSection(True)
        self.entries_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.entries_table.itemSelectionChanged.connect(self.on_selection_changed)
        
        list_layout.addWidget(self.entries_table)
        
        layout.addWidget(list_group)
        
        self.tab_widget.addTab(edit_widget, "编辑")
    
    # def create_quick_add_tab(self):
    #     """创建快速添加标签页"""
    #     quick_widget = QWidget()
    #     layout = QVBoxLayout(quick_widget)
    #     
    #     # 预设规则
    #     preset_group = QGroupBox("预设规则")
    #     preset_layout = QGridLayout(preset_group)
    #     
    #     # 广告屏蔽
    #     adblock_btn = QPushButton("添加广告屏蔽规则")
    #     adblock_btn.clicked.connect(lambda: self.add_preset_rules("adblock"))
    #     preset_layout.addWidget(adblock_btn, 0, 0)
    #     
    #     # 社交媒体屏蔽
    #     social_btn = QPushButton("添加社交媒体屏蔽")
    #     social_btn.clicked.connect(lambda: self.add_preset_rules("social"))
    #     preset_layout.addWidget(social_btn, 0, 1)
    #     
    #     # 视频网站屏蔽
    #     video_btn = QPushButton("添加视频网站屏蔽")
    #     video_btn.clicked.connect(lambda: self.add_preset_rules("video"))
    #     preset_layout.addWidget(video_btn, 1, 0)
    #     
    #     # 游戏网站屏蔽
    #     game_btn = QPushButton("添加游戏网站屏蔽")
    #     game_btn.clicked.connect(lambda: self.add_preset_rules("game"))
    #     preset_layout.addWidget(game_btn, 1, 1)
    #     
    #     layout.addWidget(preset_group)
    #     
    #     # 自定义批量添加
    #     custom_group = QGroupBox("自定义批量添加")
    #     custom_layout = QVBoxLayout(custom_group)
    #     
    #     self.custom_text = QTextEdit()
    #     self.custom_text.setPlaceholderText("每行一个域名，例如:\nfacebook.com\ntwitter.com\nyoutube.com")
    #     custom_layout.addWidget(self.custom_text)
    #     
    #     custom_btn_layout = QHBoxLayout()
    #     
    #     self.add_custom_btn = QPushButton("添加自定义规则")
    #     self.add_custom_btn.clicked.connect(self.add_custom_rules)
    #     custom_btn_layout.addWidget(self.add_custom_btn)
    #     
    #     self.clear_custom_btn = QPushButton("清空")
    #     self.clear_custom_btn.clicked.connect(self.custom_text.clear)
    #     custom_btn_layout.addWidget(self.clear_custom_btn)
    #     
    #     custom_layout.addLayout(custom_btn_layout)
    #     
    #     layout.addWidget(custom_group)
    #     
    #     self.tab_widget.addTab(quick_widget, "快速添加")
    
    def create_backup_tab(self):
        """创建备份标签页"""
        backup_widget = QWidget()
        layout = QVBoxLayout(backup_widget)
        
        # 备份操作
        backup_group = QGroupBox("备份操作")
        backup_layout = QVBoxLayout(backup_group)
        
        backup_btn_layout = QHBoxLayout()
        
        self.backup_btn = QPushButton("备份当前hosts文件")
        self.backup_btn.clicked.connect(self.backup_hosts)
        backup_btn_layout.addWidget(self.backup_btn)
        
        self.restore_btn = QPushButton("从备份恢复")
        self.restore_btn.clicked.connect(self.restore_hosts)
        backup_btn_layout.addWidget(self.restore_btn)
        
        backup_layout.addLayout(backup_btn_layout)
        
        # 清空操作
        clear_group = QGroupBox("清空操作")
        clear_layout = QVBoxLayout(clear_group)
        
        self.clear_btn = QPushButton("清空hosts文件（保留注释）")
        self.clear_btn.clicked.connect(self.clear_hosts)
        clear_layout.addWidget(self.clear_btn)
        
        layout.addWidget(backup_group)
        layout.addWidget(clear_group)
        
        layout.addStretch()
        
        self.tab_widget.addTab(backup_widget, "备份")
    
    def load_hosts(self):
        """加载hosts文件内容"""
        try:
            self.current_content = self.hosts_manager.read_hosts()
            self.content_text.setText(''.join(self.current_content))
            self.update_entries_table()
            self.statusBar().showMessage("hosts文件加载成功")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载hosts文件失败: {str(e)}")
    
    def update_entries_table(self):
        """更新条目表格"""
        entries, _ = self.hosts_manager.parse_hosts(self.current_content)
        
        self.entries_table.setRowCount(len(entries))
        
        for i, (_, ip, domains, _) in enumerate(entries):
            self.entries_table.setItem(i, 0, QTableWidgetItem(ip))
            self.entries_table.setItem(i, 1, QTableWidgetItem(domains[0] if domains else ""))
            self.entries_table.setItem(i, 2, QTableWidgetItem(" ".join(domains[1:]) if len(domains) > 1 else ""))
    
    def add_entry(self):
        """添加新条目"""
        ip = self.ip_input.text().strip()
        domain = self.domain_input.text().strip()
        alias = self.alias_input.text().strip()
        
        if not ip or not domain:
            QMessageBox.warning(self, "警告", "IP地址和域名不能为空！")
            return
        
        try:
            # 构建新行
            new_line = f"{ip} {domain}"
            if alias:
                new_line += f" {alias}"
            new_line += "\n"
            
            # 添加到内容
            self.current_content.append(new_line)
            
            # 保存到文件
            self.hosts_manager.write_hosts(self.current_content)
            
            # 更新界面
            self.load_hosts()
            
            # 清空输入框
            self.ip_input.clear()
            self.domain_input.clear()
            self.alias_input.clear()
            
            self.statusBar().showMessage("条目添加成功")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"添加条目失败: {str(e)}")
    
    def on_selection_changed(self):
        """选择改变时的处理"""
        has_selection = len(self.entries_table.selectedItems()) > 0
        self.delete_btn.setEnabled(has_selection)
        self.edit_btn.setEnabled(has_selection)
    
    def delete_selected(self):
        """删除选中的条目"""
        selected_rows = set()
        for item in self.entries_table.selectedItems():
            selected_rows.add(item.row())
        
        if not selected_rows:
            return
        
        reply = QMessageBox.question(self, "确认删除", 
                                   f"确定要删除选中的 {len(selected_rows)} 个条目吗？",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                # 获取要删除的行号
                entries, comments = self.hosts_manager.parse_hosts(self.current_content)
                rows_to_delete = sorted(selected_rows, reverse=True)
                
                for row in rows_to_delete:
                    if row < len(entries):
                        line_num = entries[row][0]
                        del self.current_content[line_num]
                
                # 保存文件
                self.hosts_manager.write_hosts(self.current_content)
                
                # 更新界面
                self.load_hosts()
                
                self.statusBar().showMessage("条目删除成功")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"删除条目失败: {str(e)}")
    
    def edit_selected(self):
        """编辑选中的条目"""
        selected_items = self.entries_table.selectedItems()
        if not selected_items:
            return
        
        row = selected_items[0].row()
        entries, _ = self.hosts_manager.parse_hosts(self.current_content)
        
        if row >= len(entries):
            return
        
        _, ip, domains, _ = entries[row]
        
        # 获取新值
        new_ip, ok1 = QInputDialog.getText(self, "编辑条目", "IP地址:", text=ip)
        if not ok1:
            return
        
        new_domain, ok2 = QInputDialog.getText(self, "编辑条目", "主域名:", text=domains[0] if domains else "")
        if not ok2:
            return
        
        new_alias, ok3 = QInputDialog.getText(self, "编辑条目", "别名:", text=" ".join(domains[1:]) if len(domains) > 1 else "")
        if not ok3:
            return
        
        try:
            # 构建新行
            new_line = f"{new_ip} {new_domain}"
            if new_alias:
                new_line += f" {new_alias}"
            new_line += "\n"
            
            # 替换原行
            line_num = entries[row][0]
            self.current_content[line_num] = new_line
            
            # 保存文件
            self.hosts_manager.write_hosts(self.current_content)
            
            # 更新界面
            self.load_hosts()
            
            self.statusBar().showMessage("条目编辑成功")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"编辑条目失败: {str(e)}")
    
    # def add_preset_rules(self, rule_type):
    #     """添加预设规则"""
    #     rules = {
    #         "adblock": [
    #             "0.0.0.0 doubleclick.net",
    #             "0.0.0.0 googleadservices.com",
    #             "0.0.0.0 googlesyndication.com",
    #             "0.0.0.0 googletagservices.com",
    #             "0.0.0.0 ads.yahoo.com",
    #             "0.0.0.0 adsystem.amazon.com",
    #             "0.0.0.0 adsystem.amazon-adsystem.com",
    #             "0.0.0.0 ads.google.com",
    #             "0.0.0.0 pagead2.googlesyndication.com",
    #             "0.0.0.0 adnxs.com"
    #         ],
    #         "social": [
    #             "0.0.0.0 facebook.com",
    #             "0.0.0.0 www.facebook.com",
    #             "0.0.0.0 m.facebook.com",
    #             "0.0.0.0 twitter.com",
    #             "0.0.0.0 www.twitter.com",
    #             "0.0.0.0 mobile.twitter.com",
    #             "0.0.0.0 instagram.com",
    #             "0.0.0.0 www.instagram.com",
    #             "0.0.0.0 linkedin.com",
    #             "0.0.0.0 www.linkedin.com",
    #             "0.0.0.0 tiktok.com",
    #             "0.0.0.0 www.tiktok.com"
    #         ],
    #         "video": [
    #             "0.0.0.0 youtube.com",
    #             "0.0.0.0 www.youtube.com",
    #             "0.0.0.0 m.youtube.com",
    #             "0.0.0.0 youtu.be",
    #             "0.0.0.0 bilibili.com",
    #             "0.0.0.0 www.bilibili.com",
    #             "0.0.0.0 m.bilibili.com",
    #             "0.0.0.0 netflix.com",
    #             "0.0.0.0 www.netflix.com",
    #             "0.0.0.0 twitch.tv",
    #             "0.0.0.0 www.twitch.tv"
    #         ],
    #         "game": [
    #             "0.0.0.0 steamcommunity.com",
    #             "0.0.0.0 store.steampowered.com",
    #             "0.0.0.0 steam-chat.com",
    #             "0.0.0.0 discord.com",
    #             "0.0.0.0 discordapp.com",
    #             "0.0.0.0 leagueoflegends.com",
    #             "0.0.0.0 www.leagueoflegends.com",
    #             "0.0.0.0 playvalorant.com",
    #             "0.0.0.0 www.playvalorant.com"
    #         ]
    #     }
    #     
    #     if rule_type not in rules:
    #         return
    #     
    #     reply = QMessageBox.question(self, "确认添加", 
    #                                f"确定要添加 {len(rules[rule_type])} 条 {rule_type} 规则吗？",
    #                                QMessageBox.Yes | QMessageBox.No)
    #     
    #     if reply == QMessageBox.Yes:
    #         try:
    #             # 添加注释
    #             comment = f"\n# {rule_type.upper()} rules\n"
    #             self.current_content.append(comment)
    #             
    #             # 添加规则
    #             for rule in rules[rule_type]:
    #                 self.current_content.append(rule + "\n")
    #             
    #             # 保存文件
    #             self.hosts_manager.write_hosts(self.current_content)
    #             
    #             # 更新界面
    #             self.load_hosts()
    #             
    #             self.statusBar().showMessage(f"{rule_type} 规则添加成功")
    #             
    #         except Exception as e:
    #             QMessageBox.critical(self, "错误", f"添加规则失败: {str(e)}")
    # 
    # def add_custom_rules(self):
    #     """添加自定义规则"""
    #     text = self.custom_text.toPlainText().strip()
    #     if not text:
    #         QMessageBox.warning(self, "警告", "请输入要屏蔽的域名！")
    #         return
    #     
    #     domains = [line.strip() for line in text.split('\n') if line.strip()]
    #     
    #     reply = QMessageBox.question(self, "确认添加", 
    #                                f"确定要添加 {len(domains)} 条自定义规则吗？",
    #                                QMessageBox.Yes | QMessageBox.No)
    #     
    #     if reply == QMessageBox.Yes:
    #         try:
    #             # 添加注释
    #             comment = "\n# Custom Block Rules\n"
    #             self.current_content.append(comment)
    #             
    #             # 添加规则
    #             for domain in domains:
    #                 self.current_content.append(f"0.0.0.0 {domain}\n")
    #             
    #             # 保存文件
    #             self.hosts_manager.write_hosts(self.current_content)
    #             
    #             # 更新界面
    #             self.load_hosts()
    #             
    #             # 清空输入
    #             self.custom_text.clear()
    #             
    #             self.statusBar().showMessage("自定义规则添加成功")
    #             
    #         except Exception as e:
    #             QMessageBox.critical(self, "错误", f"添加自定义规则失败: {str(e)}")
    
    def backup_hosts(self):
        """备份hosts文件"""
        try:
            backup_path = self.hosts_manager.backup_hosts()
            QMessageBox.information(self, "备份成功", f"hosts文件已备份到:\n{backup_path}")
            self.statusBar().showMessage("备份成功")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"备份失败: {str(e)}")
    
    def restore_hosts(self):
        """恢复hosts文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择备份文件", "", "Text files (*.txt);;All files (*)")
        
        if file_path:
            reply = QMessageBox.question(self, "确认恢复", 
                                       "确定要恢复hosts文件吗？当前内容将被覆盖！",
                                       QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                try:
                    shutil.copy2(file_path, self.hosts_manager.hosts_file)
                    self.load_hosts()
                    QMessageBox.information(self, "恢复成功", "hosts文件已恢复")
                    self.statusBar().showMessage("恢复成功")
                except Exception as e:
                    QMessageBox.critical(self, "错误", f"恢复失败: {str(e)}")
    
    def clear_hosts(self):
        """清空hosts文件"""
        reply = QMessageBox.question(self, "确认清空", 
                                   "确定要清空hosts文件吗？只保留注释！",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                default_content = """# Copyright (c) 1993-2009 Microsoft Corp.
#
# This is a sample HOSTS file used by Microsoft TCP/IP for Windows.
#
# This file contains the mappings of IP addresses to host names. Each
# entry should be kept on an individual line. The IP address should
# be placed in the first column followed by the corresponding host name.
# The IP address and the host name should be separated by at least one
# space.
#
# Additionally, comments (such as these) may be inserted on individual
# lines or following the machine name denoted by a '#' symbol.
#
# For example:
#
#      102.54.94.97     rhino.acme.com          # source server
#       38.25.63.10     x.acme.com              # x client host
#
# localhost name resolution is handled within DNS itself.
#	127.0.0.1       localhost
#	::1             localhost
"""
                self.hosts_manager.write_hosts([default_content])
                self.load_hosts()
                QMessageBox.information(self, "清空成功", "hosts文件已清空")
                self.statusBar().showMessage("清空成功")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"清空失败: {str(e)}")
    
    def open_hosts_file(self):
        """打开hosts文件"""
        try:
            if platform.system() == "Windows":
                os.startfile(self.hosts_manager.hosts_file)
            else:
                subprocess.run(["xdg-open", self.hosts_manager.hosts_file])
        except Exception as e:
            QMessageBox.critical(self, "错误", f"打开文件失败: {str(e)}")


def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setApplicationName("Hosts文件快速编辑器")
    app.setApplicationVersion("1.0")
    
    # 设置应用图标（如果有的话）
    # app.setWindowIcon(QIcon("icon.png"))
    
    window = HostsEditorGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
