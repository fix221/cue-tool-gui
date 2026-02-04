#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""解析CUE标签页模块"""

import tkinter as tk
from tkinter import ttk, messagebox
import os

from cue_tool.cue_parser import extract_details_from_cue_file


class ParseTab:
    """解析CUE标签页"""
    def __init__(self, app):
        self.app = app

        # 解析标签页
        parse_tab = ttk.Frame(app.notebook)
        app.notebook.add(parse_tab, text="解析CUE文件")

        # CUE文件选择区域
        file_frame = ttk.LabelFrame(parse_tab, text="CUE 文件", padding=10)
        file_frame.pack(fill=tk.X, pady=5)

        ttk.Label(file_frame, text="文件路径:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        ttk.Entry(file_frame, textvariable=app.cue_path_var, width=50).grid(
            row=0, column=1, padx=5, pady=5, sticky=tk.W)
        ttk.Button(file_frame, text="浏览...", command=app.browse_cue_file).grid(
            row=0, column=2, padx=5, pady=5)

        # 歌曲列表区域
        songs_frame = ttk.LabelFrame(parse_tab, text="歌曲列表", padding=10)
        songs_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        # 创建Treeview组件
        columns = ("序号", "歌曲名称", "歌手")
        self.songs_tree = ttk.Treeview(songs_frame, columns=columns, show="headings", height=8)

        for col in columns:
            self.songs_tree.heading(col, text=col)
            self.songs_tree.column(col, width=100, anchor=tk.W)

        self.songs_tree.column("序号", width=50)
        self.songs_tree.column("歌曲名称", width=250)
        self.songs_tree.pack(fill=tk.BOTH, expand=True)

        # 按钮区域
        button_frame = ttk.Frame(parse_tab, padding=5)
        button_frame.pack(fill=tk.X, pady=5)

        self.parse_button = ttk.Button(button_frame, text="解析 CUE 文件", command=self.parse_cue_file)
        self.parse_button.pack(side=tk.LEFT, padx=5)

        # 进度条和状态区域
        status_frame = ttk.Frame(parse_tab, padding=5)
        status_frame.pack(fill=tk.X, pady=5)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, side=tk.LEFT, expand=True, padx=5)

        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(status_frame, textvariable=self.status_var).pack(side=tk.RIGHT, padx=5)

    def parse_cue_file(self):
        """解析CUE文件并显示歌曲列表"""
        cue_path = self.app.cue_path_var.get()
        if not cue_path:
            messagebox.showwarning("警告", "请先选择CUE文件")
            return

        if not os.path.exists(cue_path):
            messagebox.showerror("错误", f"指定的CUE文件不存在: {cue_path}")
            return

        # 清空现有列表
        for item in self.songs_tree.get_children():
            self.songs_tree.delete(item)

        # 更新状态
        self.status_var.set("正在解析CUE文件...")
        self.app.root.update_idletasks()

        try:
            # 解析CUE文件
            song_titles, song_singers, original_file_format, starttimes, endtimes = extract_details_from_cue_file(cue_path)

            if not song_titles:
                messagebox.showerror("错误", "未能从CUE文件中提取到歌曲信息")
                self.status_var.set("就绪")
                return

            # 显示歌曲列表
            for i, (title, singer) in enumerate(zip(song_titles, song_singers)):
                self.songs_tree.insert("", tk.END, values=(i+1, title, singer))

            self.status_var.set(f"已解析 {len(song_titles)} 首歌曲")
            self.app.song_titles = song_titles
            self.app.song_singers = song_singers

            # 启用下载和分割按钮
            self.app.download_tab_frame.download_lyrics_button.configure(state="normal")
            self.app.split_tab_frame.split_button.configure(state="normal")

        except Exception as e:
            messagebox.showerror("错误", f"解析CUE文件时出错: {str(e)}")
            self.status_var.set("就绪")
