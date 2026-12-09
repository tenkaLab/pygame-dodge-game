import os
import pathlib
import shutil
import subprocess
import sys

from .context import BuildContext
from .exceptions import BuildError


# PyInstaller の設定ファイル(ゲームごとの差分は環境変数 GAME_ROOT と config.toml から取る)
SPEC_FILE = pathlib.Path(__file__).resolve().parent / "game.spec"


def main(context: BuildContext) -> None:
    """PyInstaller で x64 向け実行ファイルを <build_root>/dist に作る。"""
    print("Building for x64...")

    # game.spec は環境変数からゲームのルートを受け取る。
    # os.environ を書き換えず、子プロセスにだけ渡す。
    env = {**os.environ, "GAME_ROOT": str(context.game_root)}

    # --noconfirm: 既存の出力を確認なしで上書き / --clean: PyInstaller のキャッシュを破棄
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--distpath", str(context.build_root / "dist"),
        "--workpath", str(context.build_root / "work"),
        str(SPEC_FILE),
    ]

    try:
        subprocess.run(cmd, check=True, env=env)
    except subprocess.CalledProcessError as e:
        # 失敗した中途半端な成果物を残さない
        shutil.rmtree(context.build_root, ignore_errors=True)
        raise BuildError("PyInstaller build process failed.") from e

    print("x64 build completed.")
    print(f"Build artifacts are located in: {(context.build_root / 'dist').resolve()}")
