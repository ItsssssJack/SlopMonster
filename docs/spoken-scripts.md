# From voiceover script to captions

[SlopMonster](../README.md) · [Command reference](commands.md)

## Read the script before recording

Paste this into Codex with the skill installed.

```text
Use $slopmonster to review this short voiceover for speech. Quote each
line that could trip me up when I read it aloud. Keep the deliberate beats.
Draft:
Specs. Backlog. Tickets.
I replaced the microphone.
It works now.
Could you try it?
```

To run the same check in a terminal, save the spoken lines as UTF-8 plain text in `script.txt`. Put each intended line of delivery on its own line. Leave out stage directions. Run from the checkout root.

```bash
python3 tools/deslop.py speech script.txt
```

The opening gets a fragment warning. The microphone gives “It works now” a subject. The closing question addresses the listener. You can keep all three beats in the opening if you intend to pause after each one.

| Speech finding | What to listen for |
| --- | --- |
| Stacked fragments | At least three short beats on a line, with two of them two words or shorter. |
| Comma splice | Two clauses compressed into a single breath. A short introductory phrase can stay. |
| Poster fragment | A short slogan such as “The future of work.” Try saying what the subject does. |
| Unclear reference | A later line starts with “it”, “this” or “that” and the previous sentence offers no obvious subject. A blank line clears that context. |
| Audience address | The entire script goes by without addressing the listener directly. A documentary narrator might choose this deliberately. |

These English heuristics use a small verb list and nearby words. They can miss an unfamiliar verb or a subject introduced earlier in the scene. The command accepts `-` for stdin. All findings are advisory and exit 0. An unreadable or empty script exits 2. [Upstream proposal by Rishabh Rawat](https://github.com/ItsssssJack/SlopMonster/issues/17)

## Transcribe a rehearsal locally

Only `transcribe` needs Whisper. From a SlopMonster checkout containing the [setup script](../tools/setup_whisper.py), run this once on Linux or macOS with Python 3.11 or newer, venv support and internet access. Python 3.12 is the tested interpreter.

```bash
python3.12 tools/setup_whisper.py
```

Setup creates a private Python environment under `~/.local/share/slopmonster/whisper`, installs the [pinned audio packages](../requirements-audio.txt) and by default downloads the English `tiny.en` model (about 78 MB, plus Python packages). It verifies each model file by SHA-256, loads the model on CPU offline and prints the command for your checkout. Replace `take.wav` with your recording and pick a new output filename.

```bash
audio_dir="$HOME/.local/share/slopmonster/whisper"
"$audio_dir/venv/bin/python" tools/deslop.py transcribe take.wav \
  --model "$audio_dir/tiny.en" --language en > take.json
```

To use another location, pass `--prefix /path/to/empty-directory` to setup. Rerun the same command after an interruption. Setup reuses verified files and downloads missing or damaged ones. Package and model downloads happen during setup. Transcription runs locally. You can install multiple models under the same prefix. Each has its own directory and shares the Python environment. If you already have Whisper JSON produced with `--word_timestamps True`, start with that file. [English model](https://huggingface.co/Systran/faster-whisper-tiny.en) · [Whisper CLI](https://github.com/openai/whisper/blob/main/whisper/transcribe.py)

### Choose a model for your recording

For Spanish captions, install a multilingual model and tell setup which language you intend to transcribe. For recordings in different languages, use `auto`. Setup prints a transcription command with your selections. You can change the language for the next recording by passing a different code to `transcribe`.

```bash
python3.12 tools/setup_whisper.py --list-models
python3.12 tools/setup_whisper.py --list-languages
python3.12 tools/setup_whisper.py --model small --language es
```

For a short test model and a larger model in the same environment, run `python3.12 tools/setup_whisper.py --model tiny --model small --language es`. To pick them from a menu, use [interactive setup](releases.md#interactive-setup).

With the default prefix, run either of these after installing `small`. The output is in the language spoken in the recording.

```bash
audio_dir="$HOME/.local/share/slopmonster/whisper"
"$audio_dir/venv/bin/python" tools/deslop.py transcribe voz.wav --model "$audio_dir/small" --language es > voz.json
"$audio_dir/venv/bin/python" tools/deslop.py transcribe interview.wav --model "$audio_dir/small" --language auto > interview.json
```

With no options, setup keeps the lightweight English default. Supplying only `--language es` or `--language auto` selects multilingual `tiny`. An explicit multilingual model defaults to detection. Names ending in `.en` support English only. For Cantonese (`yue`), choose `large-v3` or `large-v3-turbo` explicitly. The model list includes approximate download sizes. Compare a representative clip before choosing a larger model. [Whisper model sizes and languages](https://github.com/openai/whisper#available-models-and-languages) · [Multilingual small model](https://huggingface.co/Systran/faster-whisper-small)

Whisper estimates when each word begins and ends. SlopMonster uses those timings to write either SRT captions or karaoke ASS. For SRT, check that each phrase appears on time. For karaoke, replay individual highlights against the recording. Correcting a word’s spelling keeps its original timing. To move a highlight, edit its start and end times. [Word timestamps in faster-whisper](https://github.com/SYSTRAN/faster-whisper#word-level-timestamps)

### Set up audio from v0.1.0

The fork’s historical v0.1.0 archive predates the setup script. From its extracted directory, these commands install the same packages and fetch the model into a local cache.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-audio.txt
model_dir="$HOME/.cache/slopmonster/models/tiny.en"
.venv/bin/python -c 'from huggingface_hub import snapshot_download; import sys; snapshot_download("Systran/faster-whisper-tiny.en", revision="0d3d19a32d3338f10357c0889762bd8d64bbdeba", local_dir=sys.argv[1], allow_patterns=["config.json", "tokenizer.json", "vocabulary.txt", "model.bin"])' "$model_dir"
.venv/bin/python tools/deslop.py transcribe take.wav --model "$model_dir" --language en > take.json
```

## Try a timestamped comparison without a recording

This example uses a hand-written transcript so you can run it offline with standard Python.

```bash
work=$(mktemp -d)
printf '%s\n' 'We may ship Friday.' > "$work/script.txt"
cat > "$work/take.json" <<'JSON'
{"segments":[{"words":[
  {"word":"We","start":0.0,"end":0.3},
  {"word":"will","start":0.4,"end":0.6},
  {"word":"ship","start":0.6,"end":1.0},
  {"word":"Monday.","start":2.5,"end":3.0}
]}]}
JSON
python3 tools/deslop.py rehearsal "$work/script.txt" "$work/take.json"
```

Replay **0.400 seconds** for the stronger commitment and **2.500 seconds** for the changed day. The comparison prints the differing words in both versions and exits 1. An omitted word points to the next spoken word or the end of the take. The comparison ignores case and sentence punctuation. A matching word sequence exits 0. Listen before deciding whether the speaker or the transcript needs a correction.

## Correct once and export both subtitle files

Keep the raw transcript for comparison. Copy it to a new file, then correct the `word` fields while listening. For a misspelled name, edit the spelling in place. If you split a word into two entries, give each entry its own timing. Both exporters read the timed words even if a segment also has an older `text` field.

```bash
cp "$work/take.json" "$work/corrected.json"
python3 tools/deslop.py captions "$work/corrected.json" --format srt > "$work/take.srt"
python3 tools/deslop.py captions "$work/corrected.json" --format ass > "$work/take.ass"
```

Open the SRT for ordinary captions. Open the ASS in a player with karaoke support for the color sweep. In this example the first caption ends at 1.000 seconds. The next one starts at 2.500 seconds, when “Monday” begins. Shorter gaps also keep their time in the ASS animation. Each cue contains up to eight words. Segment boundaries and pauses of at least 0.6 seconds start a new cue.

Times are seconds from the start of the recording, up to 100 hours exclusive. A cue must span at least one display tick after rounding (one millisecond in SRT or one hundredth of a second in ASS). Keep entries in order and avoid overlaps. Both commands accept `-` for a transcript on stdin. For rehearsal comparison, only one of the two inputs can use stdin. Invalid input exits 2. [ASS karaoke tags](https://aegisub.org/docs/latest/ass_tags/#karaoke-effect)
