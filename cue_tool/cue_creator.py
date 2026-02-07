#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""CUE 文件创建模块"""

import os
import logging
import subprocess
from mutagen import File
from utils.file_utils import ensure_directory

logger = logging.getLogger(__name__)


def merge_audio_files(audio_files, output_path, progress_callback=None):
    """
    使用 ffmpeg 合并多个音频文件

    Args:
        audio_files: 音频文件列表
        output_path: 输出文件路径
        progress_callback: 进度回调函数(current, total)

    Returns:
        tuple: (是否成功, 时长列表(秒))
    """
    try:
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir:
            ensure_directory(output_dir)

        # 获取每个文件的时长
        durations = []
        logger.info("开始获取音频文件时长...")
        for i, audio_file in enumerate(audio_files):
            logger.info(f"处理文件 {i+1}/{len(audio_files)}: {audio_file}")
            duration = get_audio_duration(audio_file)
            if duration is None:
                logger.error(f"无法获取文件时长: {audio_file}")
                return False, []
            durations.append(duration)
            logger.info(f"  时长: {duration:.2f}秒")

        # 检查所有文件是否为同一种格式
        formats = set()
        for audio_file in audio_files:
            _, ext = os.path.splitext(audio_file)
            formats.add(ext.lower())

        # 获取输出文件的格式
        _, output_ext = os.path.splitext(output_path)
        output_ext = output_ext.lower()

        # 根据输出格式选择编码器
        if output_ext == '.flac':
            codec = 'flac'
        elif output_ext == '.mp3':
            codec = 'libmp3lame'
        elif output_ext == '.wav':
            codec = 'pcm_s16le'
        elif output_ext == '.m4a':
            codec = 'aac'
        else:
            codec = 'flac'  # 默认

        # 诊断信息
        logger.info(f"音频文件数量: {len(audio_files)}")
        logger.info(f"输入文件格式: {formats}")
        logger.info(f"输出格式: {output_ext}, 编码器: {codec}")

        # 创建合并列表文件（使用绝对路径）
        list_file_path = output_path + ".txt"
        with open(list_file_path, "w", encoding="utf-8") as f:
            for audio_file in audio_files:
                # 转换为绝对路径
                abs_path = os.path.abspath(audio_file)
                # 转换为正斜杠（Windows下ffmpeg需要）
                abs_path = abs_path.replace("\\", "/")
                # 转义特殊字符（只转义单引号）
                abs_path = abs_path.replace("'", "'\\''")
                f.write(f"file '{abs_path}'\n")

        logger.info(f"合并列表文件: {list_file_path}")

        # 读取并记录列表文件内容（诊断用）
        with open(list_file_path, "r", encoding="utf-8") as f:
            list_content = f.read()
            logger.info(f"列表文件内容:\n{list_content}")

        # 使用 ffmpeg concat 协议合并，统一使用重新编码
        logger.info("使用重新编码模式")
        cmd = [
            "ffmpeg",
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_file_path,
            "-map_metadata", "0",
            "-metadata", "title=",
            "-metadata", "track=",
            "-metadata", "tracknumber=",
            "-c:a", codec,
        ]

        # 添加压缩级别（仅flac支持）
        if codec == 'flac':
            cmd.append("-compression_level")
            cmd.append("8")

        cmd.append(output_path)

        logger.info(f"执行ffmpeg命令: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')

        # 记录ffmpeg输出
        if result.stdout:
            logger.info(f"ffmpeg stdout: {result.stdout}")
        if result.stderr:
            # 过滤掉一些常规的进度信息
            stderr_lines = [line for line in result.stderr.split('\n')
                          if line and 'frame=' not in line and 'time=' not in line]
            if stderr_lines:
                logger.warning(f"ffmpeg stderr: {' '.join(stderr_lines)}")

        # 不删除临时文件，方便调试
        logger.info(f"列表文件保留在: {list_file_path}")

        if result.returncode != 0:
            logger.error(f"ffmpeg 合并失败，返回码: {result.returncode}")
            logger.error(f"错误详情: {result.stderr}")
            return False, []

        # 验证输出文件
        if not os.path.exists(output_path):
            logger.error(f"输出文件不存在: {output_path}")
            return False, []

        output_size = os.path.getsize(output_path)
        logger.info(f"音频文件合并成功: {output_path}, 大小: {output_size / (1024*1024):.2f} MB")

        # 验证输出文件时长
        output_duration = get_audio_duration(output_path)
        total_input_duration = sum(durations)
        logger.info(f"输入总时长: {total_input_duration:.2f}秒 ({total_input_duration/60:.2f}分钟)")
        logger.info(f"输出时长: {output_duration:.2f}秒 ({output_duration/60:.2f}分钟)")

        if abs(output_duration - total_input_duration) > 1.0:
            logger.warning(f"输出时长与输入不匹配！可能合并不完整")

        return True, durations

    except Exception as e:
        logger.error(f"合并音频文件失败: {e}", exc_info=True)
        return False, []


def get_audio_duration(audio_path):
    """
    获取音频文件时长

    Args:
        audio_path: 音频文件路径

    Returns:
        float: 时长（秒），失败返回 None
    """
    try:
        audio = File(audio_path)
        if audio and hasattr(audio, "info"):
            return audio.info.length
        return None
    except Exception as e:
        logger.error(f"获取音频时长失败: {e}")
        return None


def create_cue_file(output_path, album_title, performer, song_titles, song_singers,
                    start_times=None, audio_file=None):
    """
    创建 CUE 文件（单文件模式）

    Args:
        output_path: CUE 文件输出路径
        album_title: 专辑标题
        performer: 歌手/艺术家
        song_titles: 歌曲标题列表
        song_singers: 歌手列表
        start_times: 每首歌的开始时间列表（可选，单位：秒）
        audio_file: 音频文件名（可选）

    Returns:
        bool: 是否成功创建
    """
    try:
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir:
            ensure_directory(output_dir)

        # 如果没有指定音频文件，使用输出路径的文件名
        if audio_file is None:
            audio_file = os.path.splitext(os.path.basename(output_path))[0] + ".wav"

        # 构建 CUE 文件内容
        cue_content = []

        # 添加文件信息
        cue_content.append(f'PERFORMER "{performer}"')
        cue_content.append(f'TITLE "{album_title}"')
        cue_content.append(f'FILE "{audio_file}" WAVE')
        cue_content.append("")

        # 添加音轨信息
        for i, (title, singer) in enumerate(zip(song_titles, song_singers)):
            track_num = i + 1
            cue_content.append(f"  TRACK {track_num:02d} AUDIO")
            cue_content.append(f'    TITLE "{title}"')
            cue_content.append(f'    PERFORMER "{singer}"')

            # 添加索引时间（如果提供了）
            if start_times and i < len(start_times):
                start_time = start_times[i]
                minutes = int(start_time // 60)
                seconds = int(start_time % 60)
                frames = int((start_time % 1) * 75)
                cue_content.append(f"    INDEX 01 {minutes:02d}:{seconds:02d}:{frames:02d}")

            cue_content.append("")

        # 写入文件
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(cue_content))

        logger.info(f"CUE 文件已创建: {output_path}")
        return True

    except Exception as e:
        logger.error(f"创建 CUE 文件失败: {e}")
        return False
