# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for Umbrella – Student Attendance Tracker.
Builds a single-folder distribution (--onedir).

Usage:
    pyinstaller Umbrella.spec
"""

import os

block_cipher = None
ROOT = os.path.abspath(".")

a = Analysis(
    ["gui.py"],
    pathex=[ROOT],
    binaries=[],
    datas=[
        # Bundle templates and static assets
        (os.path.join(ROOT, "templates"), "templates"),
        (os.path.join(ROOT, "static", "css"), os.path.join("static", "css")),
        (os.path.join(ROOT, "static", "js"), os.path.join("static", "js")),
    ],
    hiddenimports=[
        "app",
        "auth",
        "routes",
        "config",
        "models",
        "timetable_data",
        "flask",
        "flask_sqlalchemy",
        "flask_login",
        "flask_wtf",
        "wtforms",
        "email_validator",
        "flaskwebgui",
        "sqlalchemy.dialects.sqlite",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Umbrella",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # No console window — GUI only
    icon=None,      # Add your .ico here if you want a custom icon
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="Umbrella",
)
