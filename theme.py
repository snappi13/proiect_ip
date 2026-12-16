"""Culorile celor două teme și fontul aplicației."""
from tkinter import font

FONTS = ["Arial Narrow", "Liberation Sans Narrow", "Arial"] 

THEMES = {
    "white": {
        "bg": "#fafaf9",
        "block": "#dbdbdb",    # peretii din fundalul animat
        "text": "#000000",
        "muted": "#8c8c8c",    # butoanele basic
        "accent": "#e41f2b",   # butoanele active
        "maze": {
            "wall": "#222222",
            "free": "#ffffff",
            "grid": "#dddddd",     
            "start": "#2ecc71",
            "exit": "#e74c3c",
            "path": "#3498db",     # drumul final
            "visited": "#f9e79f",  
            "head": "#e67e22",     # celula unde este DFS-ul
            "stack": "#fad7a0",    # celule care mai sunt pe stiva
        },
    },
    "dark": {
        "bg": "#161616",
        "block": "#303030",
        "text": "#f2f2f2",
        "muted": "#7a7a7a",
        "accent": "#ff3b46",
        "maze": {
            "wall": "#4d4d4d",
            "free": "#161616",
            "grid": "#262626",
            "start": "#2ecc71",
            "exit": "#e74c3c",
            "path": "#3498db",
            "visited": "#6b5d1f",
            "head": "#e67e22",
            "stack": "#75491a",
        },
    },
}


def font_family():
    installed = font.families()
    return next((name for name in FONTS if name in installed), "Helvetica")
