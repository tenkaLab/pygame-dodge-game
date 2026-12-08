import subprocess
import sys
import shutil
import tomllib
from typing import Any
import pathlib 

from .context import BuildContext
from .exceptions import BuildError


def rmtree(target: pathlib.Path, force: bool):
    """ビルド前に、前回のビルド結果が残っている target フォルダを削除する。

    target が存在しない、または空なら何もしない。
    中身がある場合、force=False ならコンソールで "y/N" を聞いてから削除する。

    戻り値:
        True : 削除した、または削除する必要がなかった(ビルドを続けてよい)
        False: 確認で y 以外を答えた(削除していない。ビルドは中止すべき)
    """
    if target.exists() and any(target.iterdir()):
        if not force:
            answer = input(
                f'The output directory "{target}" and ALL ITS CONTENTS will be REMOVED! Continue? [y/N]: '
            ).strip().lower()

            if answer not in ("y", "yes"):
                return False
        shutil.rmtree(target)
    return True

def load_game_config(path) -> dict[str, Any]:
    """path/config.toml を読み、title や icon_image_path などの設定を dict で返す。"""
    with open(path /  "config.toml", "rb") as f:
        return tomllib.load(f)

def _abort(context: BuildContext, message: str, cause: Exception | None = None) -> None:
    """ビルドを中断する: 
    今回の出力フォルダのbuild_rootを丸ごと削除し、BuildError を投げる。
    """
    shutil.rmtree(context.build_root, ignore_errors=True)
    raise BuildError(message) from cause


def main(context: BuildContext) -> None:
    """pygbag で WASM(Web)向けにビルドし、結果を <build_root>/wasm に移す。"""
    print("Building for WASM...")

    # 最終的な成果物の置き場所
    destination = context.build_root / "wasm"
    if not rmtree(destination, context.force):
        _abort(context, "WASM build canceled.")

    # pygbag は <game_root>/build に出力する。前回の残りがあると混ざるので先に消す
    generated = context.game_root / "build"
    if not rmtree(generated, context.force):
        _abort(context, "WASM build canceled.")

    game_root = context.game_root

    game_config = load_game_config(game_root  / "game")

    app_name = game_config["title"]
    icon_image_path: pathlib.Path = (game_root  / "game" / game_config["icon_image_path"]).resolve()

    # pygbag は UTF-8 モード(-Xutf8)で実行する(Windows の文字コード対策)
    cmd = [
        sys.executable,
        "-Xutf8",
        "-m",
        "pygbag",
        "--app_name",
        app_name,
        "--title",
        app_name,
        "--icon",
        str(icon_image_path),
        "--build",
        str(context.game_root)
    ]

    # pygbag で生成 -> 成果物を移動。失敗したら build_root ごと削除して中断
    try:
        subprocess.run(cmd, check=True)
        shutil.move(str(generated), str(destination))
    except (subprocess.CalledProcessError, OSError) as e:
        _abort(context, "pygbag build process failed.", e)

    print("WASM build completed.")
    print(f"Build artifacts are located in: {(destination / 'web').resolve()}")
