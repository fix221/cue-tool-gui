# CUE 工具

一个功能强大的音频 CUE 文件处理工具，支持创建、解析、分割音频文件以及下载歌词。

## 功能特性

- **创建 CUE 文件**：从文件夹中的音频文件自动提取元数据并生成 CUE 文件
- **解析 CUE 文件**：解析 CUE 文件，显示歌曲列表（包括歌曲名称、歌手）
- **分割音频文件**：根据 CUE 文件中的时间戳，使用 ffmpeg 分割大型音频文件
- **下载歌词**：根据歌曲名称和歌手自动下载歌词文件

## 支持的音频格式

- MP3
- FLAC
- WAV
- 其他 ffmpeg 支持的格式

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

```bash
# 安装依赖
pip install -r requirements.txt

# 运行程序
python main.py
```

## 系统要求

- Python 3.7+
- ffmpeg（用于音频分割功能）
- tk（通常随 Python 一起安装）

## 项目结构

```
cue-tool/
├── cue_tool/              # 核心模块
│   ├── __init__.py
│   ├── cue_parser.py      # CUE 文件解析
│   ├── audio_splitter.py  # 音频分割
│   ├── lyrics_downloader.py # 歌词下载
│   └── metadata_extractor.py # 元数据提取
├── gui/                   # GUI 模块
│   ├── __init__.py
│   ├── main_window.py     # 主窗口
│   ├── create_tab.py      # 创建标签页
│   ├── parse_tab.py       # 解析标签页
│   ├── split_tab.py       # 分割标签页
│   └── download_tab.py    # 下载标签页
├── utils/                 # 工具模块
│   ├── __init__.py
│   ├── logger.py          # 日志配置
│   └── file_utils.py      # 文件工具
├── main.py                # 程序入口
├── requirements.txt       # 依赖列表
└── README.md              # 项目说明
```

## 许可证

MIT License
