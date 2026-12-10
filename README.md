# pygame-dodge-game

[日本語](./docs/README.ja.md)

## About

This is a learning project to create a small dodge game with Pygame while building a reusable game development template.

## Play Locally

### Install Python 3.13.9

### Clone this repository

```bash
git clone https://github.com/tenkaLab/pygame-dodge-game.git
cd pygame-dodge-game
```

### Create a virtual environment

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

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Start the Game

```bash
python run.py
```

Select the game you want to start from the menu.

## Build

Use `build.py` to build a game. Complete the setup in [Play Locally](#play-locally) first (the build tools are included in `requirements.txt`).

```bash
python build.py --game dodge-game --x64
```

### Options

| Option | Description |
| --- | --- |
| `--game NAME` | **Required.** Name of the game directory to build. It must be directly under the project root and contain a `.game-root` file. |
| `--x64` | Build a native executable with PyInstaller (default). |
| `--wasm` | Build for the web with pygbag. |
| `--all` | Build both `--x64` and `--wasm`. |
| `--output-dir DIR` | Use `DIR` as the output directory itself. Default: `build/<game>_v<version>_<timestamp>`. |
| `--overwrite` | Remove and recreate the output directory if it already exists. Without `--output-dir`, the timestamp is dropped from the default name (`build/<game>_v<version>`). |
| `--force` | Skip confirmation prompts when removing existing files. |

`--x64`, `--wasm` and `--all` cannot be combined. If none is given, `--x64` is used.

### Output

| Target | Location |
| --- | --- |
| x64 | `<output>/dist` |
| WASM | `<output>/wasm/web` |

`<output>` is the output directory described above. The build fails if it already exists unless `--overwrite` is given. If the build fails, the output directory is removed.

### Examples

```bash
# Native executable (x64)
python build.py --game dodge-game

# Web build into a fixed directory, overwriting any previous result
python build.py --game dodge-game --wasm --output-dir build/ci --overwrite --force
```

### GitHub Actions

On every push to `main`, the workflow in `.github/workflows/build.yml` runs the WASM build and publishes `build/ci/wasm/web` to GitHub Pages.

## Play Online

Visit: https://tenkalab.github.io/pygame-dodge-game/

## Screenshot

<p align="center">
  <img src="docs/images/screenshot/v0.3/0.png" width="250">
  <img src="docs/images/screenshot/v0.3/2.png" width="250">

</p>

<p align="center">
  <img src="docs/images/screenshot/v0.3/1.png" width="250">
  <img src="docs/images/screenshot/v0.3/3.png" width="250">
</p>
