import argparse
import pathlib
import subprocess
import sys


class RunError(Exception):
    pass


ROOT = pathlib.Path(__file__).resolve().parent


def parse_args():
    parser = argparse.ArgumentParser(
        prog='run.py',
        description='Run the game locally.',
        epilog='Example usage: python run.py --game dodge-game'
    )

    # 起動するゲームのディレクトリ名(project root 直下)
    parser.add_argument("--game", required=True, help="Name of the game directory to run (must contain .game-root).")

    return parser.parse_args()


def resolve_game_dir(name: str) -> pathlib.Path:
    """--game で指定された名前のゲームディレクトリを返す。

    project root 直下に存在し、その直下に ".game-root" と "main.py" があることを確認する。
    """
    # "../x" や "a/b" のような、root 直下以外を指す指定は拒否する
    if pathlib.Path(name).name != name or name in ("", ".", ".."):
        raise RunError(f"Invalid game directory name: {name}")

    game_root = ROOT / name
    if not game_root.is_dir():
        raise RunError(f"Game directory not found: {game_root}")
    if not (game_root / ".game-root").is_file():
        raise RunError(f".game-root not found in: {game_root}")
    if not (game_root / "main.py").is_file():
        raise RunError(f"main.py not found in: {game_root}")

    return game_root


def main():
    args = parse_args()
    game_root = resolve_game_dir(args.game)

    cmd = [
        sys.executable,
        str(game_root / "main.py"),
    ]
    # ゲーム側のエラーはゲームのプロセスが表示済みなので、終了コードだけ引き継ぐ。
    result = subprocess.run(cmd)
    if result.returncode != 0:
        sys.exit(result.returncode)


if __name__ == "__main__":
    try:
        main()
    except RunError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
