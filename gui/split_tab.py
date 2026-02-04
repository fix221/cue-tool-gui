#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""分割文件标签页模块"""

import tkinter as tk
from tkinter import filedialog, ttk
from threading import Thread

from cue_tool.audio_splitter import split_file_func


class SplitTab:
    """分割文件标签页"""
    def __init__(self, app):
        self.app = app

        # 分割标签页
        split_tab = ttk.Frame(app.notebook)
        app.notebook.add(split_tab, text="分割文件")

        # 输出目录选择区域
        output_frame = ttk.LabelFrame(split_tab, text="输出设置", padding=10)
        output_frame.pack(fill=tk.X, pady=5)

        self.output_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(output_frame, text="指定输出目录", variable=self.output_var,
                       command=self.toggle_output_dir).grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)

        self.output_path_var = tk.StringVar()
        self.output_entry = ttk.Entry(output_frame, textvariable=self.output_path_var, width=50)
        self.output_entry.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        self.output_entry.configure(state="disabled")

        self.browse_output_dir_button = ttk.Button(output_frame, text="浏览...", command=self.browse_output_dir,
                                                   state="disabled")
        self.browse_output_dir_button.grid(row=0, column=2, padx=5, pady=5)

        # 按钮区域
        button_frame = ttk.Frame(split_tab, padding=5)
        button_frame.pack(fill=tk.X, pady=5)

        self.split_button = ttk.Button(button_frame, text="分割文件", command=app.split_file, state="disabled")
        self.split_button.pack(side=tk.RIGHT, padx=5)

        # 进度条和状态区域
        status_frame = ttk.Frame(split_tab, padding=5)
        status_frame.pack(fill=tk.X, pady=5)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, side=tk.LEFT, expand=True, padx=5)

        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(status_frame, textvariable=self.status_var).pack(side=tk.RIGHT, padx=5)

    def browse_output_dir(self):
        """浏览并选择输出目录"""
        dir_path = filedialog.askdirectory(title="选择输出目录")
        if dir_path:
            self.output_path_var.set(dir_path)

    def toggle_output_dir(self):
        """启用或禁用输出目录选择"""
        state = "normal" if self.output_var.get() else "disabled"
        self.output_path_var.set("")
        self.output_entry.configure(state=state)
        self.browse_output_dir_button.configure(state=state)

    def split_file(self):
        """分割文件"""
        if not hasattr(self.app, 'song_titles') or not self.app.song_titles:
            messagebox.showwarning("警告", "请先解析CUE文件")
            return

        # 获取输出目录
        output_dir = self.output_path_var.get() if self.output_var.get() else None

        # 重置进度条
        self.progress_var.set(0)

        # 在单独线程中执行分割，避免阻塞UI
        split_thread = Thread(target=self._split_file_thread, args=(output_dir,))
        split_thread.daemon = True
        split_thread.start()

    def _split_file_thread(self, output_dir):
        """分割文件的线程函数"""
        try:
            self.status_var.set("开始分割文件...")
            from tkinter import messagebox
            split_file_func(
                self.app.cue_path_var.get(),
                output_dir,
                lambda c, t: self.app.update_progress(c, t, "split"),
                messagebox
            )
            self.status_var.set("文件分割完成！")
            messagebox.showinfo("成功", "文件分割完成！")
        except Exception as e:
            self.status_var.set("分割过程中出错")
            messagebox.showerror("错误", f"分割文件时出错: {str(e)}")
