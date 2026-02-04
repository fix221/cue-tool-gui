#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""文件工具模块"""

import os
import re


def clean_filename(filename):
    """
    清理文件名中的非法字符

    Args:
        filename: 原始文件名

    Returns:
        str: 清理后的文件名
    """
    return "".join(c for c in filename if c not in r'\/:*?"<>|')


def ensure_directory(directory):
    """
    确保目录存在，不存在则创建

    Args:
        directory: 目录路径

    Returns:
        str: 目录路径
    """
    if directory and not os.path.exists(directory):
        os.makedirs(directory)
    return directory


def get_file_extension(filepath):
    """
    获取文件扩展名

    Args:
        filepath: 文件路径

    Returns:
        str: 文件扩展名（不含点）
    """
    _, ext = os.path.splitext(filepath)
    return ext[1:].lower() if ext else ""
