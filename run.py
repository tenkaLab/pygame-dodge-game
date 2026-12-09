import pathlib
import questionary
import subprocess
import sys


class RunError(Exception):
    pass


ROOT = pathlib.Path(__file__).resolve().parent


def find_game_dirs():
    """ 
    project root 直下のディレクトリたちから、
    ".game-root"ファイルを格納しているディレクトリだけを抽出する。
    """
    game_dirs = [
        d for d in ROOT.iterdir()
        if d.is_dir() and (d / ".game-root").is_file()
    ]

    if not game_dirs:
        raise RunError("No game projects found.")

    return game_dirs


def select_game():

    game_dirs = find_game_dirs()

    choice_game = questionary.select(
        "ゲームの選択:", 
        choices=[
            questionary.Choice(d.name, value=d) for d in game_dirs
        ]
    ).ask()
        
    if choice_game is None:
        raise RunError("Game selection was cancelled.")

    if not choice_game.is_dir():
        raise RunError(f"Invalid game directory: {choice_game}")

    return choice_game


def main():
    game_root = select_game()
    cmd = [
        sys.executable,
        f"{game_root / 'main.py'}",
    ]
    # ゲーム側のエラーはゲームのプロセスが表示済みなので、終了コードだけ引き継ぐ。
    result = subprocess.run(cmd)
    if result.returncode != 0:
        sys.exit(result.returncode)


if __name__ == "__main__":
    main()