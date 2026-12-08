
# -*- mode: python ; coding: utf-8 -*-

import pathlib
import sys
import tomllib
import os


# SPECPATH は PyInstaller が渡す、この .spec があるディレクトリ
ROOT = pathlib.Path(SPECPATH).resolve()

# ゲームのルートは build_x64.py が環境変数 GAME_ROOT で渡してくる
game_root = pathlib.Path(os.environ["GAME_ROOT"])
game_src_dir = game_root / "game"

IS_WINDOWS = sys.platform == "win32"
IS_MACOS = sys.platform == "darwin"


# ゲーム設定(config.toml)を読み込む
with open(game_src_dir /  "config.toml", "rb") as f:
    config = tomllib.load(f)


# アプリ名・バージョン・バンドルID(macOS)・アイコンは config.toml で管理
APP_NAME = config["title"]
VERSION = config["version"]
BUNDLE_IDENTIFIER = config["bundle_identifier"]

ICON_PATH = str(
    (game_src_dir / config["icon_image_path"]).resolve()
)


# Analysis: main.py から import をたどって必要なモジュールを集める
a = Analysis(
    [str(game_root / "main.py")],

    pathex=[str(game_root)],

    binaries=[],

    # 実行ファイルに同梱する非コードのファイル(設定・画像など)。(元パス, 展開先) の組
    datas=[
        (
            str(game_src_dir / "config.toml"),
            "game",
        ),
        (
            str(game_src_dir / "package" / "assets"),
            "game/package/assets",
        ),
        (
            str(game_src_dir / "app" / "assets"),
            "game/app/assets",
        ),
    ],

    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

# PYZ: 集めた Python モジュールを1つにまとめたアーカイブ
pyz = PYZ(a.pure)


# EXE: 実行ファイル本体(console=False でコンソール窓を出さない)
exe = EXE(
    pyz,
    a.scripts,
    [],

    exclude_binaries=True,

    name=APP_NAME,

    debug=False,
    bootloader_ignore_signals=False,

    strip=False,
    upx=True,

    console=False,

    icon=ICON_PATH,
)


# COLLECT: 実行ファイルと依存ファイルを dist/<APP_NAME>/ フォルダにまとめる
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,

    strip=False,
    upx=True,

    name=APP_NAME,
)


# macOS のみ: COLLECT の結果を .app にまとめる
if IS_MACOS:

    app = BUNDLE(
        coll,

        name=f"{APP_NAME}.app",

        icon=ICON_PATH,

        bundle_identifier=BUNDLE_IDENTIFIER,

        info_plist={
            "CFBundleName": APP_NAME,
            "CFBundleDisplayName": APP_NAME,
            "CFBundleShortVersionString": str(VERSION),
        },
    )
