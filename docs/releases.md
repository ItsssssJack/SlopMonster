# Install a tagged SlopMonster release

The release installer reads tags from `ItsssssJack/SlopMonster`. Until the first stable tag is available, use a checkout. [Upstream tags](https://github.com/ItsssssJack/SlopMonster/tags) · [Release notes](../CHANGELOG.md)

## Use a checkout before a tag is available

From the checkout directory containing `SKILL.md`, run this on Linux or macOS to make the skill available in a fresh Codex session. The command creates a link at the usual skill path. If that path is already occupied, it reports an error and preserves the existing installation.

```bash
python3 - <<'PYTHON'
import os
from pathlib import Path

source = Path.cwd()
if not (source / "SKILL.md").is_file():
    raise SystemExit("Run this from the SlopMonster checkout.")
home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
target = home / "skills" / "slopmonster"
target.parent.mkdir(parents=True, exist_ok=True)
target.symlink_to(source, target_is_directory=True)
print(target)
PYTHON
```

Keep the checkout at that path and update it with Git. To uninstall the linked skill, remove the symlink you created. A managed tagged installation needs an available destination.

## Interactive setup

From a checkout that includes [the terminal installer](../tools/install_tui.py), run the command below on Linux or macOS with Python 3.11 or newer and curses support. Use a terminal at least 40 columns wide and 9 rows high. The TUI runs from the checkout. Selecting **Codex skill** installs the chosen published tag. For audio setup before the first upstream tag, clear **Codex skill** and select **Local transcription**.

```bash
python3.12 tools/install_tui.py
```

- Use the arrow keys to move and Enter to select. Choose the **Codex skill** for writing, SEO and script review. The skill installer needs Git and downloads the latest stable tag. To pin a release, pass `--tag` followed by a published tag name. Set `CODEX_HOME` to change the Codex destination.
- Select **Local transcription** to install Whisper. Open **Whisper models**, press Space on each model you want, then Enter to return. The list shows model file sizes. *On disk* means the expected files exist. Setup verifies their hashes before reuse. Package downloads and the shared Python environment take additional space.
- Open **Spoken language** and type a code such as `es` to filter the list. Choose *Model default* to use English with English-only models and automatic detection with multilingual models. An explicit code must work with every selected model.
- Choose **Review installation**. Press `a` to apply, Esc to edit or `q` to quit. The terminal prints progress and a transcription command for each model. You can reopen setup to add models. Clearing a selection skips it for this run and keeps existing files.

To put audio files elsewhere, launch with `--prefix /path/to/audio`. Audio-only setup works from the checkout without a Codex installation. When selecting both components, audio setup runs first. After a partial failure, rerun setup and select the remaining work. For a screen reader, a basic terminal or scripted installation, use the commands in the [release guide below](#install-the-skill-in-codex) and [audio guide](spoken-scripts.md#choose-a-model-for-your-recording).

### Try the installer in isolation

Run this from the checkout root to preview the menu or try an installation alongside your usual Codex setup.

```bash
test_dir=$(mktemp -d)
CODEX_HOME="$test_dir/codex" python3.12 tools/install_tui.py --prefix "$test_dir/audio"
```

Enable **Local transcription** and open **Whisper models**. Select multilingual `tiny` with Space and press Enter to return. Set **Spoken language** to `es` and open **Review installation**. You should see `tiny [es]` and about 78 MB of model files. Press `q` here for a preview, or `a` to install. If you also selected **Codex skill**, check the installed version with this command after setup finishes.

```bash
python3 "$test_dir/codex/skills/slopmonster/tools/deslop.py" --version
```

Keep the temporary directory while testing. The printed transcription command uses the Python environment and model under `$test_dir/audio`. After a preview, the installer prints `Setup cancelled.`

## Download a copy

Choose a published tag on the [upstream tags page](https://github.com/ItsssssJack/SlopMonster/tags) and download its source archive. To use Git, clone the repository. Open a terminal in the source directory to check the CLI version.

```bash
git clone https://github.com/ItsssssJack/SlopMonster.git
cd SlopMonster
python3 tools/deslop.py --version
```

## Install the skill in Codex

On Linux or macOS, use Python 3.9 or newer and Git 2.23 or newer for the installer. Run the following from the extracted archive or cloned repository. The installer prints the installed commit and destination after fetching the latest stable upstream tag.

```bash
python3 tools/install_release.py
```

The destination is `$CODEX_HOME/skills/slopmonster`, defaulting to `~/.codex/skills/slopmonster`. Open a fresh Codex session and try the [email review prompt](../README.md#try-it-in-codex). To add local transcription, follow the [Whisper setup guide](spoken-scripts.md#transcribe-a-rehearsal-locally).

If another installer manages that directory, use it for updates. If you linked a development checkout there yourself, update that checkout. To try the tagged installation independently, set `CODEX_HOME` to a separate directory for the command.

## Update or select an exact version

Use the installer included in the managed skill. With no version, it selects the highest published stable `vMAJOR.MINOR.PATCH` tag numerically. A prerelease such as `v1.0.0-rc.1` requires its exact tag. Use the same command with an older tag to roll back.

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/slopmonster"
python3 "$skill_dir/tools/install_release.py"
python3 "$skill_dir/tools/deslop.py" --version
```

For an exact version, pass a tag name from the upstream tags page as the positional argument. The leading `v` is optional. Reopen Codex after updating. A dirty checkout or a checkout on a development branch stops the update so you can keep your edits. [Installer source](../tools/install_release.py)

## Uninstall

For a copy created by the release installer, run the following from any directory.

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/slopmonster"
python3 "$skill_dir/tools/install_release.py" --uninstall
```

The installer moves the complete checkout into `slopmonster-backups` under your Codex home and prints its location. A new Codex session will no longer discover that copy. Any edits are available in the backup. The audio environment and model files remain in the separate directory chosen during Whisper setup. For an archive used only from the terminal, remove the extracted directory when you are finished with it.
