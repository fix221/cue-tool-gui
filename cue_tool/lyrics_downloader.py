#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""歌词下载模块"""

import os
import requests
import logging

logger = logging.getLogger(__name__)


def download_lyrics(song_titles, song_singers, output_dir=None, progress_callback=None, messagebox=None):
    """
    下载歌词并保存到指定目录

    Args:
        song_titles: 歌曲标题列表
        song_singers: 歌手列表
        output_dir: 输出目录（可选）
        progress_callback: 进度回调函数(current, total)
        messagebox: 消息框模块（用于GUI）

    Returns:
        list: 歌词列表
    """
    lyrics_list = []
    total = len(song_titles)

    # 创建输出目录（如果指定）
    if output_dir and not os.path.exists(output_dir):
        if messagebox:
            messagebox.showwarning("警告", f"输出目录 {output_dir} 不存在!")
            if messagebox.askyesno("确认", "是否创建该目录?"):
                os.makedirs(output_dir)
            else:
                return
        else:
            os.makedirs(output_dir)

    for i in range(total):
        title = song_titles[i]
        singer = song_singers[i]

        # 清理文件名中的非法字符
        safe_title = "".join([c for c in title if c not in r'\/:*?"<>|'])

        # 构建保存路径
        if output_dir:
            save_path = os.path.join(output_dir, f"{safe_title}.lrc")
        else:
            save_path = f"{safe_title}.lrc"

        url = 'https://api.lrc.cx/lyrics?title={}&artist={}'.format(title, singer)

        try:
            response = requests.get(url)
            response.raise_for_status()

            with open(save_path, 'w', encoding='utf-8') as f:
                f.write(response.text)

            logger.info(f"{title} 歌词已保存到 {save_path}")
        except requests.exceptions.RequestException as e:
            logger.error(f"下载 {title} 歌词失败: {e}")
        except Exception as e:
            logger.error(f"保存 {title} 歌词时出错: {e}")

        # 更新进度
        if progress_callback:
            progress_callback(i + 1, total)

    return lyrics_list
