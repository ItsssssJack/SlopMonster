# SlopMonster

![The five SlopMonster mascots in a line-up, one for each rule it scores you on](docs/img/hero.png)

**Turn AI-written copy into copy a human would ship.** SlopMonster is an English copy editor for Codex and a command-line scorer you can run on its own. Find the line that needs work, edit it, then check whether the edit changed a fact or a promise.

Created by Jack Roberts. This fork keeps the original artwork and MIT licence. [Original SlopMonster](https://github.com/ItsssssJack/SlopMonster) · [MIT licence](LICENSE)

## Quick start

Use Git and Python 3 (the repository tests on 3.11). The scorer uses the standard library. Run these commands in a shell:

```bash
git clone https://github.com/3pepe3/SlopMonster
cd SlopMonster
python3 tools/deslop.py --lines --text 'We can streamline your review.'
```

```text
5 words of visible copy

<text>:1 [streamline] We can streamline your review.
  AI vocabulary:
    · streamline  (1)

  score 4/5  needs a cleanse
```

The command exits 1 because one rule fired. If the point of the email is to get the draft back by Friday, say that. Only include the deadline if it is real.

```bash
python3 tools/deslop.py --text 'Please send the draft by Friday.'
```

That scores **5/5** and exits 0. For a first check on a file, run `python3 tools/deslop.py README.md`. [Python downloads](https://www.python.org/downloads/) · [Git downloads](https://git-scm.com/downloads)

### Install as a Codex skill

On Linux or macOS with Codex installed, run this from the cloned repository. It links the whole checkout so the skill can find its tools and prompt. If an installation already occupies the destination, the command prints its path.

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/slopmonster"
mkdir -p "$(dirname "$skill_dir")"
if [ -e "$skill_dir" ] || [ -L "$skill_dir" ]; then
  printf 'Existing skill: %s\n' "$skill_dir"
else
  ln -s "$PWD" "$skill_dir"
fi
```

Open a fresh Codex session, check that `slopmonster` appears in the skill list, then try:

```text
Use $slopmonster to review this email. Show the line you would change and keep the deadline.
To streamline the review, please send the signed form by Friday.
```

A review returns the score and findings. Ask for a rewrite to receive edited copy. The independent edit and blind reader require a working, authenticated Codex CLI. [Codex CLI](https://developers.openai.com/codex/cli/) · [Skill instructions](SKILL.md)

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
| <a id="tailor-a-job-application-email-or-blog-post"></a>Check a résumé against a posting | <a id="inspect-the-résumé-you-will-submit"></a>[Job application](docs/workflows.md#job-application) · Recover the text an employer might see and check the evidence behind each term. |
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
