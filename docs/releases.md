# Install a tagged SlopMonster release

A tag identifies the same source files each time you download them. For the first release of this fork, use `v0.1.0`. [Version history](https://github.com/3pepe3/SlopMonster/tags) · [Release notes](../CHANGELOG.md)

## Download a copy

Download and extract the [v0.1.0 ZIP](https://github.com/3pepe3/SlopMonster/archive/refs/tags/v0.1.0.zip) or [tar archive](https://github.com/3pepe3/SlopMonster/archive/refs/tags/v0.1.0.tar.gz). Open a terminal in the extracted folder and check the version.

```bash
python3 tools/deslop.py --version
```

The output is `SlopMonster 0.1.0`. You can run the scorer directly here. To obtain the same files using Git, run the following in a directory where you keep source checkouts.

```bash
git clone --branch v0.1.0 --depth 1 https://github.com/3pepe3/SlopMonster.git
```

## Install the skill in Codex

On Linux or macOS, use Python 3.9 or newer and Git 2.23 or newer for the installer. Run the following from the extracted archive or cloned repository. The installer fetches the exact tag from the fork and prints the tag, commit and installation path.

```bash
python3 tools/install_release.py v0.1.0
```

The destination is `$CODEX_HOME/skills/slopmonster`, defaulting to `~/.codex/skills/slopmonster`. Open a fresh Codex session and try the [email review prompt](../README.md#try-it-in-codex). Audio transcription has its own [optional dependencies](spoken-scripts.md#transcribe-a-rehearsal-locally).

If another tool such as CrazySkills manages that destination, use its update flow. If you linked a development checkout there yourself, update that checkout. To try the tagged installation independently, set `CODEX_HOME` to a separate directory for the command.

## Update or select an exact version

Use the installer included in the managed skill. With no version, it selects the highest published stable `vMAJOR.MINOR.PATCH` tag numerically. A prerelease such as `v1.0.0-rc.1` requires its exact tag. Use the same command with an older tag to roll back.

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/slopmonster"
python3 "$skill_dir/tools/install_release.py"
python3 "$skill_dir/tools/deslop.py" --version
```

For an exact version, run `python3 "$skill_dir/tools/install_release.py" 0.1.0`. The leading `v` is optional. Reopen Codex after updating. A dirty checkout or a checkout on a development branch stops the update so you can keep your edits. [Installer source](../tools/install_release.py)

## Uninstall

For a copy created by the release installer, run the following from any directory.

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/slopmonster"
python3 "$skill_dir/tools/install_release.py" --uninstall
```

The installer moves the complete checkout into `slopmonster-backups` under your Codex home and prints its location. A new Codex session will no longer discover that copy. Any edits are available in the backup. For an archive used only from the terminal, remove the extracted directory when you are finished with it.
