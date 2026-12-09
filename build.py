"""
流れ: ゲーム選択 -> ビルド用ディレクトリ作成 -> 各ビルダー(build_config/)を実行
"""

import argparse
import datetime
import pathlib
import shutil
import tomllib
from typing import Any
import questionary


from build_configs.context import BuildContext
from build_configs.exceptions import BuildError
from build_configs import build_x64, build_wasm


ROOT = pathlib.Path(__file__).resolve().parent


TARGETS = {
    "x64" : [build_x64],
    "wasm": [build_wasm],
    "all" : [build_x64, build_wasm]
}


def parse_args():
    parser = argparse.ArgumentParser(
        prog='build.py',
        description='Build the game for different platforms.',
        epilog='Example usage: python build.py --wasm'
    )

    # ターゲットは1つだけ選べる。未指定なら x64
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--x64", action="store_const", dest="target", const="x64")
    group.add_argument("--wasm", action="store_const", dest="target", const="wasm")
    group.add_argument("--all", action="store_const", dest="target", const="all")
    group.set_defaults(target="x64")

    parser.add_argument("--output-dir", type=pathlib.Path, default=None, help="Output directory for the build artifacts.")
    # 既存ファイルの削除確認(WASMビルド時)を省略する
    parser.add_argument("--force", action="store_true", help="Skip confirmation prompts when removing existing files.")

    return parser.parse_args()


def find_game_dirs() -> list[pathlib.Path]:
    # project root 直下のディレクトリたちから、".game-root"ファイルを格納しているディレクトリだけを抽出する。
    return [
        d for d in ROOT.iterdir()
        if d.is_dir() and (d / ".game-root").is_file()
    ]


def select_game_dir() -> pathlib.Path:
    game_dirs = find_game_dirs()
    if not game_dirs:
        raise BuildError("No game projects found.")

    choice: pathlib.PosixPath = questionary.select(
        "ゲームの選択:",
        choices=[
            questionary.Choice(d.name, value=d) for d in game_dirs
        ]
    ).ask()
    if choice is None:
        raise BuildError("Game selection was cancelled.")

    return choice


def make_build_dir(path: pathlib.Path) -> None:
    """ビルド成果物の出力先を新規作成する。"""
    try:
        path.mkdir(parents=True)
    except FileExistsError:
        # 既存ディレクトリへのビルドは、入れ子の move や失敗時の全削除を招くので禁止する
        raise BuildError(f"Build directory already exists: {path}") from None


def load_config(game_root: pathlib.Path) -> dict[str, Any]:
    with open(game_root / "game" / "config.toml", "rb") as f:
        return tomllib.load(f)


def dir_name(game_root: pathlib.Path) -> str:
    """出力ディレクトリ名 "<game>_v<version>_<日時>" を作る。version は config.toml から読む。"""
    config = load_config(game_root)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{game_root.name}_v{config['version']}_{timestamp}"


def main() -> None:
    args = parse_args()
    game_root = select_game_dir()
    output_base = pathlib.Path(args.output_dir) if args.output_dir else ROOT / "build"
    build_root = output_base / dir_name(game_root)
    make_build_dir(build_root)

    # 各ビルダーに渡す共通情報
    context = BuildContext(
        game_root, 
        build_root,
        args.force,
    )
    # どのビルダーが失敗・キャンセルしても、ここで build_root を1回だけ削除する
    try:
        for builder in TARGETS[args.target]:
            builder.main(context)
    except BuildError:
        shutil.rmtree(build_root, ignore_errors=True)
        raise

    print(f"ビルド完了: {build_root}")


if __name__ == "__main__":
    main()