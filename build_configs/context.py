import pathlib

from dataclasses import dataclass

@dataclass
class BuildContext:
    """build.py から各ビルダーに渡す共通情報。"""

    game_root: pathlib.Path   # ゲームのルート(main.py と game/ があるディレクトリ)
    build_root: pathlib.Path  # 今回のビルドの出力先(x64 は dist/work、wasm は wasm/ をここに作る)
    force: bool               # True なら削除確認を省略する
 