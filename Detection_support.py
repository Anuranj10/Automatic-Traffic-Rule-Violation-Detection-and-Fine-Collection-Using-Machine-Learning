#! /usr/bin/env python
# -*- coding: utf-8 -*-
#
# Support module for Detection.py

import sys

try:
    import Tkinter as tk
except ImportError:
    import tkinter as tk

try:
    import ttk
    py3 = False
except ImportError:
    import tkinter.ttk as ttk
    py3 = True


# ---------------------------------------------------------
# Store global Tkinter variables (Combobox variables etc.)
# ---------------------------------------------------------
def set_Tk_var():
    global combobox
    combobox = tk.StringVar()


# ---------------------------------------------------------
# PAGE auto-generated initialization
# ---------------------------------------------------------
def init(top, gui, *args, **kwargs):
    global w, top_level, root
    w = gui
    top_level = top
    root = top


# ---------------------------------------------------------
# Destroy window safely
# ---------------------------------------------------------
def destroy_window():
    global top_level
    try:
        top_level.destroy()
        top_level = None
    except:
        pass


# ---------------------------------------------------------
# Allow running directly (debug mode)
# ---------------------------------------------------------
if __name__ == '__main__':
    import Detection
    Detection.vp_start_gui()
