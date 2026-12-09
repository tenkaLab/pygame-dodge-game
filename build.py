"""
流れ: ゲーム指定(--game) -> ビルド用ディレクトリ作成 -> 各ビルダー(build_configs/)を実行
"""

import argparse
import datetime
import pathlib
import shutil
import tomllib
from typing import Any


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
        epilog='Example usage: python build.py --game dodge-game --wasm'
    )

    # ターゲットは1つだけ選べる。未指定なら x64
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--x64", action="store_const", dest="target", const="x64")
    group.add_argument("--wasm", action="store_const", dest="target", const="wasm")
    group.add_argument("--all", action="store_const", dest="target", const="all")
    group.set_defaults(target="x64")

    # ビルドするゲームのディレクトリ名(project root 直下)
    parser.add_argument("--game", required=True, help="Name of the game directory to build (must contain .game-root).")
    parser.add_argument("--output-dir", type=pathlib.Path, default=None, help="Output directory itself (e.g. build/ci -> build/ci/wasm/web). Default: build/<game>_v<version>_<timestamp>.")
    # 出力ディレクトリ名から日時を外し、同名の既存ディレクトリがあれば削除して作り直す
    parser.add_argument("--overwrite", action="store_true", help="Overwrite the output directory if it already exists. Without --output-dir, also drops the timestamp from the default name.")
    # 既存ファイルの削除確認(WASMビルド時)を省略する
    parser.add_argument("--force", action="store_true", help="Skip confirmation prompts when removing existing files.")

    return parser.parse_args()


def resolve_game_dir(name: str) -> pathlib.Path:
    """--game で指定された名前のゲームディレクトリを返す。

    project root 直下に存在し、その直下に ".game-root" ファイルがあることを確認する。
    """
    # "../x" や "a/b" のような、root 直下以外を指す指定は拒否する
    if pathlib.Path(name).name != name or name in ("", ".", ".."):
        raise BuildError(f"Invalid game directory name: {name}")

    game_root = ROOT / name
    if not game_root.is_dir():
        raise BuildError(f"Game directory not found: {game_root}")
    if not (game_root / ".game-root").is_file():
        raise BuildError(f".game-root not found in: {game_root}")

    return game_root


def check_safe_build_root(build_root: pathlib.Path, game_root: pathlib.Path) -> None:
    """--output-dir が、削除・上書きして危険な場所を指していないか確認する。

    build_root は失敗時や --overwrite で丸ごと削除されるので、
    project root やゲームのディレクトリ、それらを含む親は拒否する。
    """
    for protected in (ROOT, game_root):
        if protected == build_root or protected.is_relative_to(build_root):
            raise BuildError(f"Unsafe output directory: {build_root}")
    if build_root.is_relative_to(game_root):
        raise BuildError(f"Output directory must not be inside the game directory: {build_root}")


def make_build_dir(path: pathlib.Path, overwrite: bool = False) -> None:
    """ビルド成果物の出力先を新規作成する。overwrite=True なら既存のものを削除して作り直す。"""
    if overwrite and path.exists():
        shutil.rmtree(path)
    try:
        path.mkdir(parents=True)
    except FileExistsError:
        # 既存ディレクトリへのビルドは、入れ子の move や失敗時の全削除を招くので禁止する
        raise BuildError(f"Build directory already exists: {path}") from None


def load_config(game_root: pathlib.Path) -> dict[str, Any]:
    with open(game_root / "game" / "config.toml", "rb") as f:
        return tomllib.load(f)


def dir_name(game_root: pathlib.Path, with_timestamp: bool = True) -> str:
    """出力ディレクトリ名 "<game>_v<version>_<日時>" を作る。version は config.toml から読む。

    with_timestamp=False なら日時を付けない("<game>_v<version>")。
    """
    config = load_config(game_root)
    name = f"{game_root.name}_v{config['version']}"
    if not with_timestamp:
        return name
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{name}_{timestamp}"


def main() -> None:
    args = parse_args()
    game_root = resolve_game_dir(args.game)
    if args.output_dir:
        # --output-dir は出力先そのもの(名前の自動生成はしない)
        build_root = args.output_dir.resolve()
        check_safe_build_root(build_root, game_root)
    else:
        build_root = ROOT / "build" / dir_name(game_root, with_timestamp=not args.overwrite)
    make_build_dir(build_root, overwrite=args.overwrite)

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