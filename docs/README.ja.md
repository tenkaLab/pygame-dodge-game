# pygame-dodge-game

[English](../README.md)

## 概要

Pygameで小さな避けゲームを制作しながら、再利用可能なゲーム開発テンプレートの構築を目指す学習用プロジェクトです。

## ローカル環境での実行

### Python 3.13.9 のインストール

### リポジトリのクローン

```bash
git clone https://github.com/tenkaLab/pygame-dodge-game.git
cd pygame-dodge-game
```

### 仮想環境の作成

**Windows**

```bash
py -3.13 -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

### 依存関係のインストール

```bash
python -m pip install -r requirements.txt
```

### ゲームの起動

```bash
python run.py --game dodge-game
```

ゲームの選択画面が表示されるので、起動したいゲームを選びます。

## ビルド

ゲームのビルドには `build.py` を使います。先に「ローカル環境での実行」のセットアップを済ませてください（ビルドに必要なツールは `requirements.txt` に含まれています）。

```bash
python build.py --game dodge-game --x64
```

### オプション

| オプション | 説明 |
| --- | --- |
| `--game NAME` | **必須。** ビルドするゲームのディレクトリ名。プロジェクトルート直下にあり、`.game-root` ファイルを含む必要があります。 |
| `--x64` | PyInstaller で実行ファイルをビルドします（デフォルト）。 |
| `--wasm` | pygbag で Web 向けにビルドします。 |
| `--all` | `--x64` と `--wasm` の両方をビルドします。 |
| `--output-dir DIR` | `DIR` を出力先ディレクトリそのものとして使います。未指定の場合は `build/<game>_v<version>_<日時>` です。 |
| `--overwrite` | 出力先が既に存在する場合、削除して作り直します。`--output-dir` を指定しない場合は、デフォルト名から日時が外れます（`build/<game>_v<version>`）。 |
| `--force` | 既存ファイルの削除確認を省略します。 |

`--x64`・`--wasm`・`--all` は同時に指定できません。いずれも指定しない場合は `--x64` になります。

### 出力先

| ターゲット | 場所 |
| --- | --- |
| x64 | `<出力先>/dist` |
| WASM | `<出力先>/wasm/web` |

`<出力先>` は上記の出力先ディレクトリです。既に存在する場合は `--overwrite` を付けないとエラーになります。ビルドに失敗した場合、出力先ディレクトリは削除されます。

### 使用例

```bash
# 実行ファイル（x64）をビルド
python build.py --game dodge-game

# 出力先を固定し、前回の結果を上書きして Web 向けにビルド
python build.py --game dodge-game --wasm --output-dir build/ci --overwrite --force
```

### GitHub Actions

`main` ブランチへの push のたびに、`.github/workflows/build.yml` のワークフローが WASM ビルドを実行し、`build/ci/wasm/web` を GitHub Pages に公開します。
