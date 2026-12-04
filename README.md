# SlopMonster

![The five SlopMonster mascots in a line-up, from the original five rule cards](docs/img/hero.png)

**Turn AI-written copy into copy a human would ship.** SlopMonster is an English copy editor for Codex and a command-line scorer you can run on its own. Find the line that needs work, edit it, then check whether the edit changed a fact or a promise.

Created by Jack Roberts and distributed under the MIT licence. [Original SlopMonster](https://github.com/ItsssssJack/SlopMonster) · [MIT licence](LICENSE)

## Quick start

### Try it in Codex

Paste this example into a Codex chat after installing the skill.

```text
Use $slopmonster to review this email. Show the score and quote the words
you would cut. Keep the request and its deadline.
Draft: To streamline the review, please send the signed form by Friday.
```

The scorer flags `streamline` and gives the draft **5/6**. To get a replacement you can send, follow up with “Rewrite it in one sentence. Return only the email.” One possible edit is “Please send the signed form by Friday.”

For your own draft, paste the text or name a file in your Codex workspace. Include the job posting, original email or article brief when you want Codex to check an edit against its source. [Worked Codex prompts](docs/workflows.md)

### Install as a Codex skill

Before the first tagged release, [link your checkout in Codex](docs/releases.md#use-a-checkout-before-a-tag-is-available). To set up local transcription, open a terminal in the checkout and start the [interactive installer](tools/install_tui.py) with Python 3.11 or newer on Linux or macOS.

```bash
python3.12 tools/install_tui.py
```

Select **Local transcription** for Whisper. Clear **Codex skill** if you already linked your checkout or no upstream tag is available. Pick one or more models and a spoken language. Review the model sizes and destinations. Press `q` on the review screen to preview without downloading anything. [Interactive installation guide](docs/releases.md#interactive-setup) · [Test in a temporary directory](docs/releases.md#try-the-installer-in-isolation)

Once a stable tag appears on the [upstream tags page](https://github.com/ItsssssJack/SlopMonster/tags), install it from the same folder with Git installed.

```bash
python3 tools/install_release.py
```

The installer prints the commit and the Codex skill directory. You can later update to the latest stable tag, return to a specific version or uninstall. [Release installation guide](docs/releases.md)

Open a fresh Codex session, check that `slopmonster` appears in the skill list, then paste the email prompt above. The same skill reviews voiceover scripts and exports subtitles. To select a transcription model and language, follow the [local Whisper setup](docs/spoken-scripts.md#transcribe-a-rehearsal-locally). The independent edit and blind reader require an authenticated Codex CLI. [Codex CLI](https://developers.openai.com/codex/cli/) · [Skill instructions](SKILL.md)

### Try the scripts in a terminal

Clone the project if you need a checkout. Run the scripts from its root with Python 3 (CI uses 3.11).

```bash
git clone https://github.com/ItsssssJack/SlopMonster
cd SlopMonster
python3 tools/deslop.py --lines --text 'We can streamline your review.'
```

The command prints the flagged line and exits 1. Try a clean draft and then run the offline examples.

```bash
python3 tools/deslop.py --text 'Please send the signed form by Friday.'
bash examples/try-workflows.sh
```

The first command scores **6/6** and exits 0. The script compares a job posting with a CV, catches a changed email deadline and counts a phrase in a blog post. [Script source](examples/try-workflows.sh) · [All commands and exit codes](docs/commands.md)

Follow a handoff email from its first flagged sentence to a clean edit, then see what happens if someone changes the deadline. [Worked review and CI setup](docs/review-and-ci.md)

## The loop

1. **Score** the original. Each of six rule groups can cost one point.
2. **Edit** for the reader. Check that the opening answers their first question and each paragraph takes them further. Review flagged lines in that context. Keep the author's voice and any qualifications the reader relies on.
3. **Check** the revision against the original. For a second editorial opinion, run the independent Codex edit.
4. **Rescore** the exact copy you plan to use. Six points means the scorer found no blocking patterns. Read the whole draft for unsupported claims and repeated ideas. A clean score alone cannot catch either.

<a id="what-the-scorer-hunts"></a>
<a id="the-one-hard-rule"></a>

**Never invent proof.** Check every flagged customer count against its source. Use `--allow-proof` only when the evidence covers every such hit in that run. [Guide to the six rules](references/signs-of-ai-writing.md)

## Choose a workflow

| When you want to… | Start here |
| --- | --- |
| <a id="tailor-a-job-application-email-or-blog-post"></a>Check a CV or resume against a job posting | <a id="inspect-the-résumé-you-will-submit"></a>[Job application](docs/workflows.md#job-application) · Check that someone reading the PDF or Word file can find your experience and contact details. |
| <a id="test-what-a-reader-takes-away"></a>Get a useful reply to an email | [Email](docs/workflows.md#email) · Check who acts next and whether the deadline survived the edit. |
| <a id="check-keyword-frequency-and-placement"></a>Make a blog post easier to find and read | [Blog post](docs/workflows.md#blog-post) · Measure phrase placement and check whether the article answers its question. |
| Review a voiceover or make subtitles | [Spoken scripts and captions](docs/spoken-scripts.md) · Rehearse a script, compare a recording and export timed captions. |
| <a id="review-an-edit-against-its-source"></a>Run a fresh edit or investigate a failed check | <a id="the-cleanse-is-a-fresh-codex-pass"></a>[Command reference](docs/commands.md) · Look up arguments and find out what an exit code means. |

## Receipts, not claims

<a id="a-full-worked-example"></a>

The seven sentences from the recorded Jasper edit now score **4/6 before editing and 6/6 after**. The before and after are quoted for criticism and remain the original owner's material. [Jasper transcript and drafts](examples/jasper-live-run.md)

The Ridgeline Roofing case follows a page from its wireframe to the finished headlines. It shows which trade details made the copy specific and which figures still needed verification. [Ridgeline case study](examples/ridgeline-roofing.md)

## Repo map

<a id="what-this-is-built-on"></a>
<a id="test-an-editing-prompt"></a>

- [Release notes](CHANGELOG.md) — installer changes in v0.2.0 and the release history.
- [Five rewrite principles](references/principles.md) — review the opening, follow the argument and check the evidence.
- [Editorial sources and credits](references/sources.md) — trace the catalogue, editing method and original authorship.
- [Command owners and tests](docs/commands.md#verification) — run the offline suite or choose the six-call live editing test when changing the prompt.
