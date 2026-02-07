from mutagen import File
import os
import logging

logger = logging.getLogger(__name__)


def read_audio_metadata(path):
    """
    使用 mutagen easy tags 读取音频元数据
    """
    audio = File(path, easy=True)
    if audio is None or not audio.tags:
        return None

    tags = audio.tags

    def get(key):
        value = tags.get(key, [""])
        return value[0].strip() if value else ""

    return {
        "title": get("title"),
        "artist": get("artist"),
        "album": get("album"),
        "albumartist": get("albumartist") or get("artist"),
        "date": get("date"),
        "genre": get("genre"),
        "tracknumber": get("tracknumber"),
        "tracktotal": get("tracktotal"),
        "duration": getattr(audio.info, "length", 0.0),
    }

def extract_song_titles_and_singers_from_folder(folder_path):
    song_titles = []
    singers = []

    for file_name in sorted(os.listdir(folder_path)):
        song_path = os.path.join(folder_path, file_name)

        if not os.path.isfile(song_path):
            continue

        meta = read_audio_metadata(song_path)
        if not meta:
            logger.warning(f"跳过无法解析的文件: {song_path}")
            continue

        title = meta["title"]
        artist = meta["artist"]

        logger.info(
            f"{file_name} | {title} - {artist} | {meta['album']} | {meta['duration']:.2f}s"
        )

        song_titles.append(title)
        singers.append(artist)

    return song_titles, singers
