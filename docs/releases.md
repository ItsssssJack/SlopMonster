# Install a tagged SlopMonster release

A tag identifies the same source files each time you download them. Version `v0.2.0` includes the interactive installer and Whisper model selection. [Version history](https://github.com/3pepe3/SlopMonster/tags) · [Release notes](../CHANGELOG.md)

## Interactive setup

From a checkout that includes [the terminal installer](../tools/install_tui.py), run the command below on Linux or macOS with Python 3.11 or newer and curses support. Use a terminal at least 40 columns wide and 9 rows high. The TUI runs from the checkout. Selecting **Codex skill** installs the chosen published tag. The v0.1.0 archive predates the TUI and includes the [tagged install command](#install-the-skill-in-codex).

```bash
python3.12 tools/install_tui.py
```

- Use the arrow keys to move and Enter to select. Choose the **Codex skill** for writing, SEO and script review. The skill installer needs Git and downloads the latest stable tag. To pin a release, launch with `--tag v0.2.0`. Set `CODEX_HOME` to change the Codex destination.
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

Download and extract the [v0.2.0 package](https://github.com/3pepe3/SlopMonster/releases/download/v0.2.0/slopmonster-0.2.0.zip) or [tar archive](https://github.com/3pepe3/SlopMonster/archive/refs/tags/v0.2.0.tar.gz). Open a terminal in the extracted folder and check the version.

```bash
python3 tools/deslop.py --version
```

The output is `SlopMonster 0.2.0`. You can run the scorer directly here. To obtain the same files using Git, run the following in a directory where you keep source checkouts.

```bash
git clone --branch v0.2.0 --depth 1 https://github.com/3pepe3/SlopMonster.git
```

## Install the skill in Codex

On Linux or macOS, use Python 3.9 or newer and Git 2.23 or newer for the installer. Run the following from the extracted archive or cloned repository. The installer fetches the exact tag from the fork and prints the tag, commit and installation path.

```bash
python3 tools/install_release.py v0.2.0
```

The destination is `$CODEX_HOME/skills/slopmonster`, defaulting to `~/.codex/skills/slopmonster`. Open a fresh Codex session and try the [email review prompt](../README.md#try-it-in-codex). To add local transcription, follow the [Whisper setup guide](spoken-scripts.md#transcribe-a-rehearsal-locally). It includes manual instructions for the v0.1.0 archive.

If another tool such as CrazySkills manages that destination, use its update flow. If you linked a development checkout there yourself, update that checkout. To try the tagged installation independently, set `CODEX_HOME` to a separate directory for the command.

## Update or select an exact version

Use the installer included in the managed skill. With no version, it selects the highest published stable `vMAJOR.MINOR.PATCH` tag numerically. A prerelease such as `v1.0.0-rc.1` requires its exact tag. Use the same command with an older tag to roll back.

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/slopmonster"
python3 "$skill_dir/tools/install_release.py"
python3 "$skill_dir/tools/deslop.py" --version
```

For an exact version, run `python3 "$skill_dir/tools/install_release.py" 0.2.0`. The leading `v` is optional. Reopen Codex after updating. A dirty checkout or a checkout on a development branch stops the update so you can keep your edits. [Installer source](../tools/install_release.py)

## Uninstall

For a copy created by the release installer, run the following from any directory.

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/slopmonster"
python3 "$skill_dir/tools/install_release.py" --uninstall
```

The installer moves the complete checkout into `slopmonster-backups` under your Codex home and prints its location. A new Codex session will no longer discover that copy. Any edits are available in the backup. The audio environment and model files remain in the separate directory chosen during Whisper setup. For an archive used only from the terminal, remove the extracted directory when you are finished with it.
