#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""CUE 文件解析模块"""

import re
import logging
import os
from mutagen import File

logger = logging.getLogger(__name__)


def extract_details_from_cue_file(cue_file_path):
    """
    从 CUE 文件中提取歌曲信息

    Args:
        cue_file_path: CUE 文件路径

    Returns:
        tuple: (歌曲标题列表, 歌手列表, 原始文件格式, 开始时间列表, 结束时间列表)
    """
    song_titles = []
    singers = []
    starttimes = []
    endtimes = []
    original_file_name = None
    original_file_format = None

    track_re = re.compile(r"TRACK\s+\d+\s+AUDIO")
    title_re = re.compile(r'TITLE\s+"(.+?)"')
    performer_re = re.compile(r'PERFORMER\s+"(.+?)"')
    filename_re = re.compile(r'FILE\s+"([^"]+)"')
    file_re = re.compile(r'FILE\s+".+?\.(\w+)"')

    index00_re = re.compile(r"INDEX\s+00\s+(\d{2}:\d{2}:\d{2})")
    index01_re = re.compile(r"INDEX\s+01\s+(\d{2}:\d{2}:\d{2})")

    tracks = []
    current = None

    with open(cue_file_path, "r", encoding="gb2312", errors="ignore") as f:
        for raw_line in f:
            line = raw_line.strip()

            if original_file_name is None:
                m = filename_re.search(line)
                if m:
                    original_file_name = m.group(1)

            if original_file_format is None:
                m = file_re.search(line)
                if m:
                    original_file_format = m.group(1)

            if track_re.match(line):
                if current:
                    tracks.append(current)
                current = {
                    "title": None,
                    "performer": None,
                    "index00": None,
                    "index01": None,
                }
                continue

            if not current:
                continue

            if m := title_re.search(line):
                current["title"] = m.group(1)

            elif m := performer_re.search(line):
                current["performer"] = m.group(1)

            elif m := index00_re.search(line):
                cue_time = m.group(1)
                mm, ss, ff = map(int, cue_time.split(":"))
                current["index00"] = mm * 60 + ss + ff / 75

            elif m := index01_re.search(line):
                cue_time = m.group(1)
                mm, ss, ff = map(int, cue_time.split(":"))
                current["index01"] = mm * 60 + ss + ff / 75

    if current:
        tracks.append(current)

    # 生成返回值
    for i, track in enumerate(tracks):
        title = track["title"]
        singer = track["performer"]
        starttime = track["index01"]

        if i + 1 < len(tracks):
            next_track = tracks[i + 1]
            endtime = next_track["index00"] or next_track["index01"]
        else:
            audio_path = os.path.join(
                os.path.dirname(cue_file_path),
                original_file_name
            )
            audio = File(audio_path)
            if audio is None or not hasattr(audio, "info"):
                logging.error(f"{audio_path} is not a valid audio file")
                return None, None, None, None, None
            endtime = audio.info.length

        song_titles.append(title)
        singers.append(singer)
        starttimes.append(starttime)
        endtimes.append(endtime)

        logging.info(
            f"title={title}, singer={singer}, "
            f"starttime={starttime}, endtime={endtime}"
        )

    return song_titles, singers, original_file_format, starttimes, endtimes
