# SlopMonster

![The five SlopMonster mascots in a line-up, one for each rule it scores you on](docs/img/hero.png)

**Turn AI-written copy into copy a human would ship.** SlopMonster is an English copy editor for Codex and a command-line scorer you can run on its own. Find the line that needs work, edit it, then check whether the edit changed a fact or a promise.

Created by Jack Roberts. This fork keeps the original artwork and MIT licence. [Original SlopMonster](https://github.com/ItsssssJack/SlopMonster) · [MIT licence](LICENSE)

## Quick start

### Try it in Codex

Paste this example into a Codex chat after installing the skill.

```text
Use $slopmonster to review this email. Show the score and quote the words
you would cut. Keep the request and its deadline.
Draft: To streamline the review, please send the signed form by Friday.
```

The scorer flags `streamline` and gives the draft **4/5**. To get a replacement you can send, follow up with “Rewrite it in one sentence. Return only the email.” One possible edit is “Please send the signed form by Friday.”

For your own draft, paste the text or name a file in your Codex workspace. Include the job posting, original email or article brief when you want Codex to check an edit against its source. [Worked Codex prompts](docs/workflows.md)

### Install as a Codex skill

On Linux or macOS with Codex installed, run this from the repository root. The link gives the skill access to its tools and editing prompt. If the destination exists, the command prints its path. [Clone the repository](#try-the-scripts-in-a-terminal)

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/slopmonster"
mkdir -p "$(dirname "$skill_dir")"
if [ -e "$skill_dir" ] || [ -L "$skill_dir" ]; then
  printf 'Existing skill: %s\n' "$skill_dir"
else
  ln -s "$PWD" "$skill_dir"
fi
```

Open a fresh Codex session, check that `slopmonster` appears in the skill list, then paste the email prompt above. The independent edit and blind reader require an authenticated Codex CLI. [Codex CLI](https://developers.openai.com/codex/cli/) · [Skill instructions](SKILL.md)

### Try the scripts in a terminal

Clone the project if you need a checkout. Run the scripts from its root with Python 3 (CI uses 3.11).

```bash
git clone https://github.com/3pepe3/SlopMonster
cd SlopMonster
python3 tools/deslop.py --lines --text 'We can streamline your review.'
```

The command prints the flagged line and exits 1. Try a clean draft and then run the offline examples.

```bash
python3 tools/deslop.py --text 'Please send the signed form by Friday.'
bash examples/try-workflows.sh
```

The first command scores **5/5** and exits 0. The script compares a job posting with a CV, catches a changed email deadline and counts a phrase in a blog post. [Script source](examples/try-workflows.sh) · [All commands and exit codes](docs/commands.md)

## The loop

1. **Score** the original. Each of five rule groups can cost one point.
2. **Edit** for the reader. Check that the opening answers their first question and each paragraph takes them further. Review flagged lines in that context. Keep the author's voice and any qualifications the reader relies on.
3. **Check** the revision against the original. For a second editorial opinion, run the independent Codex edit.
4. **Rescore** the exact copy you plan to use. Five points means the scorer found no blocking patterns. Read the whole draft for unsupported claims and repeated ideas. A clean score alone cannot catch either.

<a id="what-the-scorer-hunts"></a>
<a id="the-one-hard-rule"></a>

**Never invent proof.** Check every flagged customer count against its source. Use `--allow-proof` only when the evidence covers every such hit in that run. [Illustrated guide to the five rules](references/signs-of-ai-writing.md)

## Choose a workflow

| When you want to… | Start here |
| --- | --- |
| <a id="tailor-a-job-application-email-or-blog-post"></a>Check a CV or resume against a job posting | <a id="inspect-the-résumé-you-will-submit"></a>[Job application](docs/workflows.md#job-application) · Check that someone reading the PDF or Word file can find your experience and contact details. |
| <a id="test-what-a-reader-takes-away"></a>Get a useful reply to an email | [Email](docs/workflows.md#email) · Check who acts next and whether the deadline survived the edit. |
| <a id="check-keyword-frequency-and-placement"></a>Make a blog post easier to find and read | [Blog post](docs/workflows.md#blog-post) · Measure phrase placement and check whether the article answers its question. |
| <a id="review-an-edit-against-its-source"></a>Run a fresh edit or investigate a failed check | <a id="the-cleanse-is-a-fresh-codex-pass"></a>[Command reference](docs/commands.md) · Look up arguments and find out what an exit code means. |

## Receipts, not claims

<a id="a-full-worked-example"></a>

The recorded Jasper edit took seven sentences from **3/5 to 5/5**. The saved texts still produce those scores. The before and after are quoted for criticism and remain the original owner's material. [Jasper transcript and drafts](examples/jasper-live-run.md)

The Ridgeline Roofing case follows a page from its wireframe to the finished headlines. It shows which trade details made the copy specific and which figures still needed verification. [Ridgeline case study](examples/ridgeline-roofing.md)

## Repo map

<a id="what-this-is-built-on"></a>
<a id="test-an-editing-prompt"></a>

- [Five rewrite principles](references/principles.md) — review the opening, follow the argument and check the evidence.
- [Editorial sources and credits](references/sources.md) — trace the catalogue, editing method and original authorship.
- [Command owners and tests](docs/commands.md#verification) — run the offline suite or choose the six-call live editing test when changing the prompt.
