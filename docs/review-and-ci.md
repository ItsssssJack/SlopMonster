# Review an edit and put the score in CI

[Quick start](../README.md#quick-start) · [Command reference](commands.md) · [Audience-specific prompts](workflows.md)

## Work through a handoff email

Sales and Support have different names for the same access period. A colleague reading the handoff needs to recognize both names and know when access ends. Paste the following into Codex with the skill installed.

```text
Use $slopmonster to review this internal handoff. Keep both teams’ names for
the access period and keep the deadline. Quote the passage that costs a
point, explain the finding, then give me a version I can paste into email.

Draft: Sales calls it a trial. Support calls it a pilot. Access ends Friday.
```

You can reproduce the score in a terminal from the checkout root. Use a temporary directory to keep the original and the proposed edit side by side.

```bash
work=$(mktemp -d)
printf '%s\n' 'Sales calls it a trial. Support calls it a pilot. Access ends Friday.' > "$work/original.txt"
python3 tools/deslop.py --lines "$work/original.txt"
```

**The original scores 5/6 and exits 1.** The two adjacent sentences each give the same thing a different label. The scorer names that pattern `relabel-pairing`. It also points out the repeated word “calls” as an advisory. Both team names matter here, so deleting the second sentence would make the handoff worse.

```bash
printf '%s\n' 'Sales uses “trial” and Support uses “pilot” for the same access period. Access ends Friday.' > "$work/edit.txt"
python3 tools/deslop.py --lines "$work/edit.txt"
```

**The edit scores 6/6 and exits 0.** The output still highlights “access” as an echo. Keeping that word makes the deadline clear. A green score can come with a suggestion you have good reason to leave alone.

### Catch a factual change that passes the style check

Try substituting Monday for Friday in the edit. The copy still reads well.

```bash
sed 's/Friday/Monday/' "$work/edit.txt" > "$work/wrong-date.txt"
python3 tools/deslop.py "$work/wrong-date.txt"
python3 tools/deslop.py compare "$work/edit.txt" "$work/wrong-date.txt"
```

The first command scores 6/6. The comparison exits 1 and prints `calendar terms: friday → monday` with the two lines. Use the deadline in the source email. If a date really changed, confirm it with the sender. [Other changes the comparison checks](commands.md#compare-two-drafts)

## Use the scorer in CI

For this fork, the simplest gate is one command in a shell step. The runner needs Python 3 and a checkout containing the tools. Give the scorer each document as a file so it can select the right input format and print clickable file locations on compatible terminals.

```bash
python3 tools/deslop.py --lines README.md
```

For multiple documents in a shell script, propagate the first failure. The following example runs entirely offline from this repository’s root.

```bash
for page in README.md docs/*.md; do
  python3 tools/deslop.py --lines "$page" || exit "$?"
done
```

| Scorer exit | What it means in a build |
| --- | --- |
| 0 | All six groups passed. Review any advisory messages when editing the passage. |
| 1 | At least one group fired. Open the reported line and read the sentences around it. |
| 2 | The scorer could not evaluate the input. Check the path, file encoding and whether there is visible prose. |

A consumer already using the scorer’s exit status can keep its gate. A dashboard parsing `score 5/5` needs the new denominator. A historical 5/5 and a current 6/6 cover different checks. Re-run both drafts on the same version when comparing an edit over time. [Repository CI](../.github/workflows/slop.yml) · [Version and release notes](../CHANGELOG.md)

## Find the script behind a result

| When you are working on… | Start here |
| --- | --- |
| Scoring and command dispatch | [Public scorer](../tools/deslop.py) |
| The sixth rule’s patterns and false positives | [Clause-pairing checks](../tools/slopmonster/clause_pairing.py) and [scorer regression cases](../tests/test_deslop.py) |
| Text extraction or unexpected source lines | [HTML and Markdown input handling](../tools/slopmonster/copy_input.py) |
| The independent model edit | [Shell command](../tools/cleanse.sh), [editing prompt](../prompts/cleanse.txt) and [offline wrapper tests](../tests/test_cleanse.sh) |
| Reproducing a job, email or blog workflow | [Offline demo](../examples/try-workflows.sh) and [workflow guide](workflows.md) |
| Installing the skill or choosing Whisper models | [Terminal installer](../tools/install_tui.py) and [keyboard tests](../tests/test_install_tui.py) |
| Checking model downloads or language compatibility | [Audio setup](../tools/setup_whisper.py), [pinned model files](../tools/slopmonster/whisper_models.json) and [setup tests](../tests/test_setup_whisper.py) |

To check a local change, run the [offline verification commands](commands.md#verification). The separate live preservation test makes six Codex calls and compares the returned text against fixed drafts.
