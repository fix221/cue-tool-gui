#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""创建CUE标签页模块"""

import tkinter as tk
from tkinter import ttk, messagebox
import os

from cue_tool.metadata_extractor import extract_song_titles_and_singers_from_folder
from cue_tool.cue_creator import create_cue_file, merge_audio_files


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

        # 获取音频文件列表
        audio_extensions = ('.mp3', '.wav', '.flac', '.ape', '.m4a')
        audio_files = [f for f in os.listdir(folder_path)
                      if f.lower().endswith(audio_extensions)]
        audio_files.sort()

        if not audio_files:
            messagebox.showerror("错误", "文件夹中没有找到音频文件")
            self.status_var.set("就绪")
            return

        # 存储音频文件列表
        self.audio_files = audio_files
        self.app.logger.info(f"找到 {len(audio_files)} 个音频文件")

        # 解析文件夹获取歌曲信息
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
        cue_path = self.app.cue_path_var.get()
        folder_path = self.app.folder_path_var.get()

        # 检查是否已解析歌曲信息
        if not hasattr(self.app, 'song_titles_create') or not self.app.song_titles_create:
            messagebox.showwarning("警告", "请先解析文件夹获取歌曲信息")
            return

        # 检查CUE文件路径
        if not cue_path:
            messagebox.showwarning("警告", "请指定CUE文件保存路径")
            return

        # 检查文件夹路径
        if not folder_path:
            messagebox.showwarning("警告", "请选择音频文件所在的文件夹")
            return

        # 检查音频文件列表
        if not hasattr(self, 'audio_files') or not self.audio_files:
            messagebox.showwarning("警告", "请先解析文件夹")
            return

        try:
            self.status_var.set("正在合并音频文件...")
            self.app.root.update_idletasks()

            # 获取歌曲信息
            song_titles = self.app.song_titles_create
            song_singers = self.app.song_singers_create

            # 使用文件夹名作为专辑标题
            album_title = os.path.basename(folder_path)

            # 生成合并后的音频文件路径
            merged_audio_path = os.path.splitext(cue_path)[0] + ".flac"
            merged_audio_name = os.path.basename(merged_audio_path)

            # 合并音频文件
            audio_file_paths = [os.path.join(folder_path, f) for f in self.audio_files]
            self.app.logger.info(f"开始合并 {len(audio_file_paths)} 个音频文件")

            success, durations = merge_audio_files(audio_file_paths, merged_audio_path)

            if not success:
                messagebox.showerror("错误", "合并音频文件失败，请检查ffmpeg是否已安装")
                self.status_var.set("合并失败")
                return

            # 计算每首歌的开始时间
            start_times = [0]
            for i in range(1, len(durations)):
                start_times.append(sum(durations[:i]))

            self.app.logger.info(f"合并完成，共 {sum(durations):.2f} 秒")

            # 创建 CUE 文件
            self.status_var.set("正在创建CUE文件...")
            self.app.root.update_idletasks()

            success = create_cue_file(
                output_path=cue_path,
                album_title=album_title,
                performer=song_singers[0] if song_singers else "未知艺术家",
                song_titles=song_titles,
                song_singers=song_singers,
                start_times=start_times,
                audio_file=merged_audio_name
            )

            if success:
                self.status_var.set("创建成功！")
                messagebox.showinfo("成功", f"CUE文件已创建:\n{cue_path}\n\n合并后的音频:\n{merged_audio_path}")
                self.app.logger.info(f"CUE文件创建成功: {cue_path}")
            else:
                self.status_var.set("创建CUE失败")
                messagebox.showerror("错误", "创建CUE文件时出错，请查看日志")

        except Exception as e:
            self.status_var.set("创建过程中出错")
            messagebox.showerror("错误", f"创建CUE文件时出错: {str(e)}")
            self.app.logger.error(f"创建CUE文件出错: {e}")
