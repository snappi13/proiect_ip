"""Culorile celor două teme și fontul aplicației."""
from tkinter import font

FONTS = ["Arial Narrow", "Liberation Sans Narrow", "Arial"]  # primul găsit pe calculator

THEMES = {
    "white": {
        "bg": "#fafaf9",
        "block": "#dbdbdb",    # pereții din fundalul animat
        "text": "#000000",
        "muted": "#8c8c8c",    # butoane dezactivate, text secundar
        "accent": "#e41f2b",   # hover, opțiunea aleasă, traseul din fundal
        "maze": {
            "wall": "#222222",
            "free": "#ffffff",
            "grid": "#dddddd",     # linia dintre celule
            "start": "#2ecc71",
            "exit": "#e74c3c",
            "path": "#3498db",     # drumul final - albastru
            "visited": "#f9e79f",  # celule explorate - galben deschis
            "head": "#e67e22",     # generare: celula în care se află DFS-ul - portocaliu
            "stack": "#fad7a0",    # generare: celule aflate încă pe stivă - portocaliu deschis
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
