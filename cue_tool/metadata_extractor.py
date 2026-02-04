#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""元数据提取模块"""

import os
import logging
from mutagen.mp3 import MP3
from mutagen.flac import FLAC

logger = logging.getLogger(__name__)


def extract_song_titles_and_singers_from_folder(folder_path):
    """
    从文件夹中提取歌曲标题和歌手信息

    Args:
        folder_path: 文件夹路径

    Returns:
        tuple: (歌曲标题列表, 歌手列表)
    """
    song_titles = []
    singers = []

    for file_name in os.listdir(folder_path):
        if file_name.endswith('.mp3'):
            song_path = os.path.join(folder_path, file_name)
            logging.info(song_path)

            audio = MP3(song_path)
            title = audio["TIT2"].text[0]
            artist = audio["TPE1"].text[0]
            album = audio["TALB"].text[0]
            duration = audio.info.length
            logging.info(f"{title} - {artist} - {album} - {duration}")

        elif file_name.endswith('.flac'):
            song_path = os.path.join(folder_path, file_name)
            audio = FLAC(song_path)
            title = audio["TITLE"][0]
            artist = audio["ARTIST"][0]
            album = audio["ALBUM"][0]
            duration = audio.info.length
            logging.info(f"{title} - {artist} - {album} - {duration}")

            song_titles.append(title)
            singers.append(artist)

    return song_titles, singers
