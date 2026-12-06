import argparse
import datetime
import pathlib
import os
import subprocess
import sys
import tomllib
from typing import Any
import questionary
import shutil


ROOT = pathlib.Path(__file__).resolve().parent
SPEC_FILE = ROOT / "game.spec"


class BuildError(Exception):
    pass


def load_config(game_dir_path: pathlib.Path) -> dict[str, Any]:
    with open(game_dir_path / "game" / "config.toml", "rb") as f:
        return tomllib.load(f)

def make_build_dir(game_version: str) -> pathlib.Path:
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    build_dir_name = f"v{game_version}_{timestamp}"
    build_dir_path = ROOT / "build" / build_dir_name
    build_dir_path.mkdir(parents=True, exist_ok=True)

    return build_dir_path

def main():
    # project root 直下のディレクトリたちから、".game-root"ファイルを格納しているディレクトリだけを抽出する。
    game_dirs = [
        d for d in ROOT.iterdir()
        if d.is_dir() and (d / ".game-root").is_file()
    ]

    if not game_dirs:
        raise BuildError("No game projects found.")

    choice_game_path = questionary.select(
        "ゲームの選択:", 
        choices=[
            questionary.Choice(d.name, value=d) for d in game_dirs
        ]
    ).ask()

    if choice_game_path is None:
        raise BuildError("Game selection was cancelled.")

    if not choice_game_path.is_dir():
        raise BuildError(f"Invalid game directory: {choice_game_path}")

    game_dir_path = choice_game_path
    config = load_config(game_dir_path)
    build_dir_path = make_build_dir(game_version= config["version"])

    os.environ["GAME_DIR_PATH"] = str(game_dir_path)

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--distpath", str(build_dir_path / "dist"),
        "--workpath", str(build_dir_path / "work"),
        str(SPEC_FILE),
    ]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        shutil.rmtree(build_dir_path, ignore_errors=True)
        raise BuildError("PyInstaller build process failed.") from e

    print(f"ビルド完了: {build_dir_path}")


if __name__ == "__main__":
    main()