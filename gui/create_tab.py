#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""创建CUE标签页模块"""

import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import os

from cue_tool.metadata_extractor import extract_song_titles_and_singers_from_folder


class CreateTab:
    """创建CUE标签页"""
    def __init__(self, app):
        self.app = app

        # 解析标签页
        create_tab = ttk.Frame(app.notebook)
        app.notebook.add(create_tab, text="创建CUE文件")

        # 文件夹选择区域
        file_frame = ttk.LabelFrame(create_tab, text="文件夹", padding=10)
        file_frame.pack(fill=tk.X, pady=5)

        file_content_frame = ttk.Frame(file_frame)
        file_content_frame.pack(fill=tk.X)

        ttk.Label(file_content_frame, text="文件夹路径:").pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Entry(file_content_frame, textvariable=app.folder_path_var, width=50).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(file_content_frame, text="浏览...", command=app.browse_folder).pack(side=tk.LEFT, padx=5, pady=5)

        # CUE文件选择区域
        cue_frame = ttk.LabelFrame(create_tab, text="CUE 文件", padding=10)
        cue_frame.pack(fill=tk.X, pady=5)

        ttk.Label(cue_frame, text="文件路径:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        ttk.Entry(cue_frame, textvariable=app.cue_path_var, width=50).grid(
            row=0, column=1, padx=5, pady=5, sticky=tk.W)
        ttk.Button(cue_frame, text="浏览...", command=app.browse_cue_file_save).grid(
            row=0, column=2, padx=5, pady=5)

        # 歌曲列表区域
        songs_frame = ttk.LabelFrame(create_tab, text="歌曲列表", padding=10)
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
        button_frame = ttk.Frame(create_tab, padding=5)
        button_frame.pack(fill=tk.X, pady=5)

        self.create_button = ttk.Button(button_frame, text="创建 CUE 文件", command=app.create_cue_file)
        self.create_button.pack(side=tk.LEFT, padx=5)

        # 进度条和状态区域
        status_frame = ttk.Frame(create_tab, padding=5)
        status_frame.pack(fill=tk.X, pady=5)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, side=tk.LEFT, expand=True, padx=5)

        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(status_frame, textvariable=self.status_var).pack(side=tk.RIGHT, padx=5)

    def parse_folder(self):
        """解析文件夹"""
        folder_path = self.app.folder_path_var.get()
        if not folder_path:
            messagebox.showwarning("警告", "请先选择文件夹")
            return

        if not os.path.exists(folder_path):
            messagebox.showerror("错误", f"指定的文件夹不存在: {folder_path}")
            return

        # 清空现有列表
        for item in self.songs_tree.get_children():
            self.songs_tree.delete(item)

        # 更新状态
        self.status_var.set("正在解析文件夹...")
        self.app.root.update_idletasks()

        # 解析文件夹
        song_titles, song_singers = extract_song_titles_and_singers_from_folder(folder_path)

        if not song_titles:
            messagebox.showerror("错误", "未能从文件夹中提取到歌曲信息")
            self.status_var.set("就绪")
            return

        # 显示歌曲列表
        for i, (title, singer) in enumerate(zip(song_titles, song_singers)):
            self.songs_tree.insert("", tk.END, values=(i+1, title, singer))

        self.status_var.set(f"已解析 {len(song_titles)} 首歌曲")
        self.app.song_titles_create = song_titles
        self.app.song_singers_create = song_singers

        # 启用下载按钮
        self.app.download_tab_frame.download_lyrics_button.configure(state="normal")

    def create_cue_file(self):
        """创建CUE文件"""
        messagebox.showinfo("提示", "此功能正在开发中")
