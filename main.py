#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""CUE 工具 GUI 入口"""

from gui.main_window import CueToolApp
import tkinter as tk


def main():
    """主函数：GUI 模式"""
    root = tk.Tk()
    app = CueToolApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
