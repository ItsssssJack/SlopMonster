# Command reference

[SlopMonster](../README.md) · [Codex prompts and worked examples](workflows.md) · [Runnable offline demo](../examples/try-workflows.sh) · [Worked review and CI setup](review-and-ci.md)

Run from the checkout root with Python 3. Most commands run locally with the Python standard library. PDF extraction also needs Poppler’s `pdftotext` on PATH. To transcribe audio, install the optional audio dependencies and provide a local Whisper model. If you already have word-timed JSON, you can compare a rehearsal and export captions with standard Python. The reader and cleanse use an authenticated Codex CLI. In examples below, filenames such as `draft.md` stand for your own documents. Use `python3 tools/deslop.py COMMAND --help` for a subcommand, or omit `COMMAND` for scorer help.

## Score

```bash
python3 tools/deslop.py --version
python3 tools/deslop.py --lines README.md
python3 tools/deslop.py --text 'Send the draft by Friday.'
printf '%s\n' 'Use `streamline` as a code sample.' | python3 tools/deslop.py --markdown -
```

A clean score exits 0. A blocking group exits 1. Empty input, unreadable files and usage errors exit 2. Each of the six groups can deduct one point. Rule six checks for repeated clause shapes. The echo and flat-splice suggestions are advisory and can appear alongside a clean score. [Rule definitions](../references/signs-of-ai-writing.md)

| Input or option | Effect |
| --- | --- |
| File | UTF-8. A `.md` file selects Markdown, `.txt` selects plain text, and other extensions select HTML. |
| `-` or `--text` | Read plain text from stdin or treat the supplied argument as literal copy. |
| `--markdown` | Extract Markdown prose from any input. The scorer skips images and struck text along with code samples. |
| `--view ID` | Score the first matching HTML element. Use explicitly closed tags for a reliable subtree boundary. Extraction skips scripts, styles, templates, the head and HTML-hidden elements. CSS and JavaScript require a browser. |
| `--lines` | Print the source line and location of each finding. A multi-line match points to its start. |
| `--allow-proof` | Report all proof hits as advisory for this run. Other groups still count. |

## Compare two drafts

```bash
python3 tools/deslop.py compare original.md edited.md
```

The report shows changed passages and their line numbers. It checks numbers, calendar terms, links, placeholders, quotes and qualifiers. It also flags word changes that suggest stronger ownership, a later delivery stage or credit transferred from a team to an individual. It reads raw UTF-8 text so a changed link destination is visible. One file may be `-` for stdin. Exit 1 means inspect the listed passages. Exit 0 means no tracked difference fired. Other changes in meaning can pass. Invalid input exits 2. [Comparison handler](../tools/slopmonster/editorial.py)

## Align with a brief

```bash
python3 tools/deslop.py align posting.txt cv.md --keyword 'PostgreSQL' --keyword 'incident response'
```

Supply one or more terms. Each gets the first exact matching excerpt from each document, ignoring case and folding whitespace. A missing term prints `no exact match`. Use the scorer’s file type conventions or pass one input through stdin. Markdown inline code counts for alignment. Exit 0 includes missing matches, and invalid input exits 2. Review synonyms and the experience behind the words before adding a term.

## Inspect keyword use

```bash
python3 tools/deslop.py seo article.md
python3 tools/deslop.py seo page.html --keyword 'roof repair' --keyword 'leak inspection'
python3 tools/deslop.py seo - --format markdown --keyword 'roof repair' < article.md
```

The report shows up to eight frequent body words after an English stopword filter. Repeat `--keyword` for non-overlapping whole-term counts per target. Each target has its own denominator of **all body words**, including common words and headings. Two uses of “roof repair” in 100 words equal two matches per 100 words and 4% word coverage.

HTML title and meta description are checked separately from the body count. H1 and H2 placement is reported for HTML and Markdown. Markdown analysis skips leading YAML front matter and fenced examples. File types follow the scorer. Override with `--format html`, `markdown` or `text`. Stdin defaults to plain text. A valid report, including zero matches, exits 0. Invalid input exits 2.

<a id="extract-a-résumé"></a>

## Read the text in a CV or resume file

```bash
python3 tools/deslop.py export cv.pdf --source cv.md > recovered.txt
python3 tools/deslop.py export cv.docx --expect 'Experience' --expect 'Billing migration'
```

Stdout contains the recovered text. Stderr reports review items. `--source` compares a UTF-8 text or Markdown original for common English section headings and visible contact details. Repeat `--expect TEXT` in the intended reading order for custom checks.

PDF uses Poppler to extract text and look for blank pages and possible columns. Each extractor invocation has a 30-second limit. Scans may require separate OCR. DOCX extraction uses Python’s standard library. Referenced headers come first, followed by body XML in document order and then referenced footers. Tables, columns and floating text boxes can warrant visual review. Exit 0 means no configured check warned. Exit 1 keeps the extracted text and reports warnings. Exit 2 means input or extraction failed. [Export handler](../tools/slopmonster/resume_export.py)

## Test a reader

```bash
python3 tools/deslop.py reader job cv.pdf --brief posting.txt
python3 tools/deslop.py reader email reply.txt --brief request.txt
python3 tools/deslop.py reader blog article.md
```

The first call receives fixed audience questions and the finished draft. A job reader looks for ownership and outcomes. An email reader looks for the actor, action and deadline. A blog reader looks for a question and its answer. An answered item needs a quote the CLI can find verbatim. An unclear item has an empty quote.

With `--brief`, a second call receives the brief and the frozen answers. Its statuses are `consistent`, `conflict`, `gap` and `unspecified`. Read the quotes to judge whether the interpretation follows. An exact quote can support a mistaken inference.

The draft can be UTF-8 text (including Markdown as supplied), HTML, PDF or DOCX. For HTML the reader gets the title and extracted body text. The brief takes UTF-8 text. One input can be `-` for stdin. Each call uses a fresh ephemeral Codex process in a temporary directory, with user configuration ignored. Set `TIMEOUT` to a positive whole number of seconds per call (default 180). Exit 0 means all questions were answered with no gaps, conflicts or export warnings. Exit 1 means review the output. Exit 2 covers input, model output and execution errors. A timeout exits 124. A missing CLI exits 127. [Reader and quotation checks](../tools/slopmonster/reader.py)

## Cleanse a draft

```bash
TIMEOUT=240 tools/cleanse.sh draft.md > edited.md
```

Use a new destination. Bash and Python pass the editing prompt and draft to a fresh read-only Codex invocation. With no filename or with `-`, the wrapper reads stdin. The default `TIMEOUT` is 180 seconds. On success stdout contains the edit and stderr contains any change notes. A missing notes marker warns and returns the whole final answer. Inspect its tail before using it.

| Exit | What to do |
| --- | --- |
| 0 | Read the edit and notes, compare it with the original, then rescore. |
| 1 | Inspect stderr for invalid timeout, empty final copy, ambiguous notes markers or another wrapper failure. |
| 64 / 66 | Pass at most one file and check that the draft is readable and contains text. |
| 124 | The model call timed out. Check the draft or increase the time limit. |
| 127 | Codex is missing. Stdout contains a manual prompt to paste into a fresh session. |

A failed Codex process passes its own status through. [Shell entry point](../tools/cleanse.sh) · [Output handling](../tools/cleanse.py) · [Model runner](../tools/slopmonster/codex_pass.py) · [Editing prompt](../prompts/cleanse.txt)

## Speech and recordings

| Command | Input and output |
| --- | --- |
| `speech SCRIPT` | Read English plain text and print line-specific advisories. |
| `transcribe AUDIO --model DIR [--language CODE]` | Run local CPU recognition and write word-timed JSON to stdout. Requires the optional audio environment. |
| `rehearsal SCRIPT TRANSCRIPT` | Compare the spoken words with the script. Exit 1 gives timestamped differences to replay. |
| `captions TRANSCRIPT --format FORMAT` | Select `srt` for ordinary subtitles or `ass` for a karaoke track. Redirect stdout to a new file. |

Transcription and caption export exit 0 on success. Invalid inputs exit 2. [Worked recording and subtitle examples](spoken-scripts.md)

Run `python3.12 tools/setup_whisper.py [--model NAME] [--language CODE] [--prefix DIR]` to install the CPU backend and your chosen model. Repeat `--model` to install several models in one environment. Use `--list-models` for names and sizes, or `--list-languages` for language codes. Pass `auto` for detection with a multilingual model. [Setup and first transcription](spoken-scripts.md#transcribe-a-rehearsal-locally)

## Release installer

For interactive selection, run `python3.12 tools/install_tui.py [--tag VERSION] [--prefix DIR]`. The TUI requires interactive input and output and a working terminal type in `TERM`. Applying successfully or quitting from review exits 0. Exit 1 reports a setup failure. Exit 2 covers invalid arguments or an unsupported terminal. Ctrl+C during the menu exits 130. [Terminal controls](releases.md#interactive-setup)

Use `python3 tools/install_release.py [VERSION]` for a tagged Codex installation or `--uninstall` to move it to a backup. [Download and update guide](releases.md)

## Verification

Run the offline checks from the repository root. Install Poppler to include the PDF fixture checks.

```bash
python3 tests/test_deslop.py
python3 tests/test_editorial.py
python3 tests/test_review.py
python3 tests/test_speech.py
python3 tests/test_install_release.py
python3 tests/test_setup_whisper.py
python3 tests/test_install_tui.py
bash tests/test_cleanse.sh
python3 tools/deslop.py examples/gate-sample.txt
for page in README.md SKILL.md CHANGELOG.md docs/*.md references/*.md examples/*.md; do
  python3 tools/deslop.py "$page" || exit 1
done
```

The suites cover the writing and export commands. Installer tests also exercise release selection, model verification and keyboard navigation through review and cancellation. The sample and all documentation pages should report 6/6. [CI workflow](../.github/workflows/slop.yml) · [Score CLI](../tools/deslop.py) · [Copy extraction](../tools/slopmonster/copy_input.py)

After editing the model prompt, `python3 tests/test_preservation.py` runs six **live Codex calls** on synthetic drafts. It checks that clean versions come back verbatim and that each paired version loses only its added opener. [Preservation cases](../tests/test_preservation.py)
