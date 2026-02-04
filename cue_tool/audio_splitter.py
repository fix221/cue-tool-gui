#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""音频分割模块"""

import os
import subprocess
import logging
from cue_tool.cue_parser import extract_details_from_cue_file

logger = logging.getLogger(__name__)


def split_file_func(cue_file_path, output_dir=None, progress_callback=None, messagebox=None):
    """
    根据 CUE 信息使用 ffmpeg 分割音频文件

    Args:
        cue_file_path: CUE 文件路径
        output_dir: 输出目录（可选）
        progress_callback: 进度回调函数(current, total)
        messagebox: 消息框模块（用于GUI）
    """
    song_titles, singers, original_file_format, starttimes, endtimes = \
        extract_details_from_cue_file(cue_file_path)

    logging.info(song_titles)
    logging.info(singers)
    logging.info(original_file_format)
    logging.info(starttimes)
    logging.info(endtimes)

    # 基本校验
    if not song_titles or len(song_titles) != len(starttimes) or len(starttimes) != len(endtimes):
        if messagebox:
            messagebox.showerror("错误", "未能从CUE文件中提取到完整的歌曲信息")
        return

    # 输出目录
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(cue_file_path), "Result")

    if not os.path.exists(output_dir):
        if messagebox:
            if messagebox.askyesno("确认", f"输出目录 {output_dir} 不存在，是否创建？"):
                os.makedirs(output_dir)
            else:
                return
        else:
            os.makedirs(output_dir)

    # 查找音频源文件（与 cue 同目录）
    cue_dir = os.path.dirname(cue_file_path)
    audio_file = None
    for f in os.listdir(cue_dir):
        if f.lower().endswith("." + original_file_format.lower()):
            audio_file = os.path.join(cue_dir, f)
            break

    if not audio_file or not os.path.exists(audio_file):
        if messagebox:
            messagebox.showerror("错误", "未找到对应的音频文件")
        return

    total = len(song_titles)

    for i in range(total):
        title = song_titles[i]
        start_time = starttimes[i]
        end_time = endtimes[i]

        # 清理非法字符
        safe_title = "".join(c for c in title if c not in r'\/:*?"<>|')
        save_path = os.path.join(
            output_dir,
            f"{i + 1:02d} - {safe_title}.{original_file_format}"
        )

        logging.info(
            f"切割 [{i + 1}/{total}] {safe_title} "
            f"({start_time:.3f} -> {end_time:.3f})"
        )

        # ffmpeg 命令
        cmd = [
            "ffmpeg",
            "-y",
            "-i", audio_file,
            "-ss", f"{start_time:.3f}",
            "-to", f"{end_time:.3f}",
            "-vn",
            "-c", "copy",
            save_path
        ]

        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            logging.error(f"ffmpeg 执行失败: {e}")
            if messagebox:
                messagebox.showerror("错误", f"分割失败：{safe_title}")
            return

        if progress_callback:
            progress_callback(i + 1, total)

    if messagebox:
        messagebox.showinfo("完成", "音频分割完成！")
