# Release notes

## 0.2.0 · 2026-12-04

- Choose the Codex skill and optional Whisper models in the [terminal installer](docs/releases.md#interactive-setup). Audio setup accepts repeated `--model` options for scripted installs.

- Added an optional [Whisper setup script](tools/setup_whisper.py) that installs the CPU backend and downloads and verifies a selected English or multilingual model. Choose a language or enable automatic detection. [Setup guide](docs/spoken-scripts.md#transcribe-a-rehearsal-locally)

## 0.1.0 · 2026-12-03

This is the first tagged release of the fork. Run `python3 tools/deslop.py --version` to print the version from the checkout.

- Install the latest stable tag or choose a specific version. [Download, update and uninstall](docs/releases.md)
- The style score is now out of six. Update any report that parses the old denominator. The CLI still exits 0 for a clean draft, 1 for a scored finding and 2 for invalid input.
- The sixth rule flags repeated clause shapes. It keeps separate paragraphs and list items apart and reports the source line with `--lines`. Repeated words and clauses joined by a comma and `and` can produce advisory findings.
- Voiceover writers can review spoken lines before recording and replay differences between a script and a local transcript. Correct the timed words once to export regular SRT or karaoke ASS subtitles. [Recording guide](docs/spoken-scripts.md)
- The fork includes checks for keyword placement, job applications, email replies, blog posts and text recovered from PDF or Word files. See the [command reference](docs/commands.md) and [worked examples](docs/workflows.md).
- Run the scorer with `python3 tools/deslop.py` and the independent editor with `tools/cleanse.sh`. Shared Python modules live in `tools/slopmonster/`. Test scripts moved from `tools/test_*` to `tests/`. The offline demo is [examples/try-workflows.sh](examples/try-workflows.sh).

Ryan Bundy contributed the original clause-pairing implementation in [upstream PR #14](https://github.com/ItsssssJack/SlopMonster/pull/14), following Ben George’s [issue #10](https://github.com/ItsssssJack/SlopMonster/issues/10).
