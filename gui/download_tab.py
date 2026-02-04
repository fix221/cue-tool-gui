#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""下载歌词标签页模块"""

import tkinter as tk
from tkinter import filedialog, ttk,messagebox
from threading import Thread

from cue_tool.lyrics_downloader import download_lyrics


class DownloadTab:
    """下载歌词标签页"""
    def __init__(self, app):
        self.app = app

        # 下载标签页
        download_tab = ttk.Frame(app.notebook)
        app.notebook.add(download_tab, text="下载歌词")

        # 输出目录选择区域
        output_frame = ttk.LabelFrame(download_tab, text="输出设置", padding=10)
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
        button_frame = ttk.Frame(download_tab, padding=5)
        button_frame.pack(fill=tk.X, pady=5)

        self.download_lyrics_button = ttk.Button(button_frame, text="下载歌词", command=app.download_lyrics, state="disabled")
        self.download_lyrics_button.pack(side=tk.RIGHT, padx=5)

        # 进度条和状态区域
        status_frame = ttk.Frame(download_tab, padding=5)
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

    def download_lyrics(self):
        """下载歌词"""
        # 检查是否有歌曲信息（来自解析CUE或文件夹）
        song_titles = getattr(self.app, 'song_titles', None) or getattr(self.app, 'song_titles_create', None)
        song_singers = getattr(self.app, 'song_singers', None) or getattr(self.app, 'song_singers_create', None)

        if not song_titles or not song_singers:
            messagebox.showwarning("警告", "请先解析CUE文件或文件夹")
            return

        # 获取输出目录
        # output_dir = self.output_path_var.get() if self.output_var.get() else self.app.cue_path_var.get()
        #output_dir获取优先级为：1.指定输出目录 2.cue文件所在目录 3.创建cue文件时指定目录
        output_dir = self.output_path_var.get() if self.output_var.get() else (self.app.cue_path_var.get() if self.app.cue_path_var.get() else self.app.folder_path_var.get())
        #用logging记录输出目录
        # 带日志文件的配置
        self.app.logger.info(f"输出目录: {output_dir}")

        # self.app.logger.info(f"输出目录: {output_dir}")
        # 重置进度条
        self.progress_var.set(0)

        # 在单独线程中执行下载，避免阻塞UI
        download_thread = Thread(target=self._download_lyrics_thread, args=(song_titles, song_singers, output_dir))
        download_thread.daemon = True
        download_thread.start()

    def _download_lyrics_thread(self, song_titles, song_singers, output_dir):
        """下载歌词的线程函数"""
        try:
            self.status_var.set("开始下载歌词...")
            
            download_lyrics(
                song_titles,
                song_singers,
                output_dir,
                lambda c, t: self.app.update_progress(c, t, "download"),
                messagebox
            )
            self.status_var.set("歌词下载完成！")
            messagebox.showinfo("成功", "歌词下载完成！")
        except Exception as e:
            self.status_var.set("下载过程中出错")
            messagebox.showerror("错误", f"下载歌词时出错: {str(e)}")
