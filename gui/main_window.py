#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""主窗口模块"""

import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from threading import Thread

from cue_tool.cue_parser import extract_details_from_cue_file
from cue_tool.lyrics_downloader import download_lyrics
from cue_tool.audio_splitter import split_file_func
from cue_tool.metadata_extractor import extract_song_titles_and_singers_from_folder

from gui.create_tab import CreateTab
from gui.parse_tab import ParseTab
from gui.split_tab import SplitTab
from gui.download_tab import DownloadTab


class CueToolApp(tk.Frame):
    """歌词下载器图形界面"""
    def __init__(self, root):
        self.root = root
        self.root.title("CUE工具")
        self.root.geometry("1000x600")
        self.root.resizable(True, True)

        # 设置中文字体
        self.style = ttk.Style()
        self.style.configure("TLabel", font=("SimHei", 10))
        self.style.configure("TButton", font=("SimHei", 10))
        self.style.configure("TProgressbar", thickness=25)

        # 共享变量
        self.cue_path_var = tk.StringVar()
        self.folder_path_var = tk.StringVar()
        self.song_titles = []
        self.song_singers = []
        self.song_titles_create = []
        self.song_singers_create = []

        # 创建标签页
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # 创建各个标签页
        self.create_tab_frame = CreateTab(self)
        self.parse_tab_frame = ParseTab(self)
        self.split_tab_frame = SplitTab(self)
        self.download_tab_frame = DownloadTab(self)

        self.notebook.enable_traversal()

        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def browse_folder(self):
        """浏览并选择文件夹"""
        dir_path = filedialog.askdirectory(title="选择文件夹")
        if dir_path:
            self.folder_path_var.set(dir_path)
            self.create_tab_frame.parse_folder()

    def browse_cue_file_save(self):
        """浏览并选择CUE文件（保存）"""
        file_path = filedialog.asksaveasfilename(
            title="选择CUE文件",
            filetypes=[("CUE文件", "*.cue"), ("所有文件", "*.*")]
        )
        if file_path:
            self.cue_path_var.set(file_path)

    def browse_cue_file(self):
        """浏览并选择CUE文件（打开）"""
        file_path = filedialog.askopenfilename(
            title="选择CUE文件",
            filetypes=[("CUE文件", "*.cue"), ("所有文件", "*.*")]
        )
        if file_path:
            self.cue_path_var.set(file_path)
            self.parse_tab_frame.parse_cue_file()

    def create_cue_file(self):
        """创建CUE文件"""
        self.create_tab_frame.create_cue_file()

    def update_progress(self, current, total, tab_type="download"):
        """更新进度条和状态"""
        progress = (current / total) * 100
        if tab_type == "download":
            self.download_tab_frame.progress_var.set(progress)
            self.download_tab_frame.status_var.set(f"正在下载 {current}/{total}")
        elif tab_type == "split":
            self.split_tab_frame.progress_var.set(progress)
            self.split_tab_frame.status_var.set(f"正在分割 {current}/{total}")
        self.root.update_idletasks()

    def split_file(self):
        """分割文件"""
        self.split_tab_frame.split_file()

    def download_lyrics(self):
        """下载歌词"""
        self.download_tab_frame.download_lyrics()

    def on_close(self):
        """关闭窗口时的处理"""
        if messagebox.askyesno("确认", "确定要退出程序吗？"):
            self.root.destroy()
