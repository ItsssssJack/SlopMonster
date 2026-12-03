# SlopMonster

![The five SlopMonster mascots, one for each scoring category](docs/img/hero.png)

SlopMonster checks English writing for common AI writing patterns and provides
instructions for editing the draft. Use it on a README, a landing page, an email or
a script.

The Python checker reports matches in five categories and gives the text a score
out of 5. The editing workflow asks an AI agent to review the draft for its intended
reader, revise it, and request an independent editing pass from Codex.

A score of 5/5 means the checker found no scored matches. You still need to review
whether the text makes sense, supports its claims and gives the reader what they
came for. The previous version of this README passed while using repetitive
metaphors and vague contrasts. That exposed a gap in the editing guidance.

## Quick start

The checker uses Python 3 and its standard library. It needs no API key or packages
to install.

```bash
git clone https://github.com/3pepe3/SlopMonster
cd SlopMonster

# Check a short draft.
python3 tools/deslop.py --text "It's not just a tool, it's a game-changing journey."
# Scores 3/5 and exits with status 1.

# Check a Markdown file.
python3 tools/deslop.py README.md

# Check text extracted from an HTML file.
python3 tools/deslop.py index.html
```

Each category with a match costs one point, regardless of how many matches it
contains. The command exits with status 0 at 5/5 and status 1 below 5/5. Empty input
also fails. Checking a file leaves its contents unchanged.

For Markdown, the checker skips fenced code blocks, inline code, images and
struck-through examples. For HTML, it removes tags and script/style contents. It
doesn't render the page, so text hidden by CSS can still be included.

## Edit a draft

Give your agent [SKILL.md](SKILL.md) and the draft. Include the intended audience
and where the writing will appear if those are unclear from the text.

1. Run the checker to identify the patterns it recognizes.
2. Review the draft's purpose and order. A README should explain the tool and show
   how to use it. An email should make its reason for writing clear.
3. Rewrite unclear or repetitive passages. Check that each sentence adds useful
   information and that claims match the supplied facts.
4. Run a fresh Codex pass, compare against the original and score the finished copy.

### Review an edit against its source

```bash
python3 tools/deslop.py --lines draft.md
python3 tools/deslop.py compare draft.md cleansed.md
```

Add `--lines` to a score to see the file, line number and source excerpt for each affected line. A phrase spanning two lines points to its start. The score still covers the full input.

The comparison flags possible increases in responsibility, delivery stage or individual credit. For example, changing “our team prototyped” to “I launched” deserves a look at the source. These warnings use directional word patterns.

The comparison prints changed passages from both files when it spots a difference in a number, a named calendar term, a link target, a placeholder, quoted wording or a qualifier such as `may`. It checks the raw source so a changed Markdown URL is visible even if the link label stays the same. Either file can be `-` for stdin. Exit 1 means review the listed edits. Exit 0 means the tracked items matched across each changed passage. Exit 2 means an input error. A change such as “accept” to “reject” can pass, so read the finished copy too.

### Tailor a job application, email or blog post

```bash
python3 tools/deslop.py align posting.txt resume.md --keyword 'PostgreSQL' --keyword 'incident response'
python3 tools/deslop.py align request.txt reply.txt --keyword 'renewal date'
python3 tools/deslop.py align brief.md article.md --keyword 'roof repair'
```

Give the skill the brief and your draft. It selects terms from the brief and uses `align` to show the first matching excerpt from each document. At the CLI, supply one or more terms with `--keyword`. Either input can be `-` for plain text on stdin. The command reads local files. Use plain text or one of the supported markup formats (HTML and Markdown). Markdown terms in inline code count for this comparison. For a PDF or Word résumé, run `export` first and pass the recovered text to `align`. A valid comparison exits 0 even if a phrase is missing. Invalid input exits 2.

For applications, look for evidence behind each term. Suppose the posting asks for PostgreSQL and the résumé says “Migrated our billing database to Postgres.” The candidate can name PostgreSQL in that bullet. If the posting also asks for incident response, a database migration gives no basis for adding that claim. Greenhouse documents both exact keyword filters and a separate matching feature that recognizes similar terms. [Greenhouse keyword filters](https://support.greenhouse.io/hc/en-us/articles/27104809835291-Talent-Filtering) · [Greenhouse Talent Matching](https://support.greenhouse.io/hc/en-us/articles/41396009937307-Talent-Matching)

For email, compare the recipient’s request with the subject and the sentence that answers it. For a blog post, compare the reader’s question with the title and the passage that answers it. Use density when repetition or placement needs a closer look.

### Test what a reader takes away

```bash
python3 tools/deslop.py reader job resume.pdf --brief posting.txt
python3 tools/deslop.py reader email reply.txt --brief request.txt
python3 tools/deslop.py reader blog article.md
```

The first Codex call sees the finished draft and fixed questions for its audience. For an application, it asks what the candidate owned and what outcome the draft attributes to that work. For email, it looks for the next actor and action, plus any deadline. For a blog post, it looks for the reader’s question and the article’s answer. Each answer needs an exact quote. The CLI rejects a quote it cannot find in the supplied text. The model can also answer “unclear.”

With `--brief`, a second call receives the brief and the saved answers from the first call. Its report shows agreement, a conflict, a gap, or an expectation the brief leaves unspecified. Inspect the quoted lines to decide whether they support the interpretation.

Each call uses a fresh ephemeral Codex session in a temporary directory with user configuration ignored. The draft can be UTF-8 text, HTML, PDF or DOCX. For HTML the reader sees the title and extracted body text. For PDF and DOCX it sees the recovered text. The optional brief accepts UTF-8 text. One input may be `-` for stdin. `TIMEOUT` sets the limit in seconds per model call (180 by default). Exit 0 means the reader answered all questions with no gaps, conflicts or export warnings. Exit 1 means something needs review. Exit 2 covers unusable input, invalid model output and other execution errors. A timeout exits 124 and a missing Codex CLI exits 127.

### Inspect the résumé you will submit

```bash
python3 tools/deslop.py export resume.pdf --source resume.md > recovered.txt
python3 tools/deslop.py export resume.docx --expect 'Experience' --expect 'Billing migration'
```

Read stdout from top to bottom to see the recovered text. Stderr flags possible column-order problems. Supply a UTF-8 text or Markdown source to check common English section headings and contact details, including visible email addresses, phone numbers and URLs. Use repeated `--expect` phrases in the intended order for unusual headings, names or project details.

PDF extraction uses Poppler’s `pdftotext` on your PATH. The tool checks pages with no text and looks for aligned gaps in the layout. OCR is outside this check. DOCX extraction uses Python’s standard library. It reads referenced headers, then the document body in XML order, then referenced footers. Tables with multiple cells per row, column settings and floating text boxes can warrant a visual check. Different application systems may recover a different reading order.

Exit 0 means the configured checks found no warnings. Exit 1 preserves the recovered text and reports review items. Exit 2 means extraction or input failed.

### Check keyword frequency and placement

```bash
python3 tools/deslop.py seo page.html --keyword 'roof repair' --keyword 'leak inspection'
python3 tools/deslop.py seo draft.md
python3 tools/deslop.py seo - --format markdown --keyword 'roof repair' < draft.md
```

Use the words your readers use for the service or problem. The report lists up to eight frequent body words after a small English stopword filter. Repeat `--keyword` for each target. Matches use whole terms, ignore case and fold repeated whitespace. Each non-overlapping occurrence counts once. Headings contribute to the body count. HTML titles and meta descriptions have their own placement checks. The report also checks H1 and H2 headings in HTML and Markdown.

**Two ways to read density.** If “roof repair” occurs twice in 100 words, the phrase occurs 2 times per 100 words and covers 4% of the words. The denominator includes common words. Each keyword gets its own report, so overlapping targets can describe some of the same words.

The file type follows the scorer's extension rules. Use `--format html`, `--format markdown` or `--format text` to override it. Stdin defaults to plain text. Markdown analysis skips fenced examples and leading YAML front matter. The report exits 0 for valid input, including a target with zero matches, and 2 for an input error.

Use the placement report to spot a page whose title never names its subject, or a paragraph that repeats a phrase awkwardly. A percentage is an editing measurement. Google recommends using readers’ terms in prominent places and identifies unnatural repetition as keyword stuffing. [Search Essentials](https://developers.google.com/search/docs/essentials) · [Google’s keyword stuffing guidance](https://developers.google.com/search/docs/essentials/spam-policies#keyword-stuffing)

### Install as a Codex skill

Copy this folder to `~/.codex/skills/slopmonster/`, then ask Codex to “use $slopmonster to review this draft” or “de-slop this email.” A review returns a score and the lines worth changing. A rewrite also returns the edited copy.

## The cleanse is a fresh Codex pass

`tools/cleanse.sh [FILE|-]` reads a UTF-8 draft from the file or stdin. With no argument it reads stdin. The wrapper uses Bash, Python 3 and the Codex CLI. It passes the draft through stdin to a fresh read-only session and reads the final message from Codex’s output file. The default time limit is 180 seconds. Set `TIMEOUT=240` for a four-minute limit.

On success stdout contains the copy and stderr carries the notes. If the model omits the notes marker, the wrapper warns and returns its entire final answer. Check the tail before using it. Exit 124 means timeout. If Codex is missing, stdout contains the manual prompt and the wrapper exits 127. A repeated notes marker or empty final copy fails with empty stdout. Exit 64 means extra arguments and 66 means an empty or unreadable draft. Codex errors propagate their exit status. Use a new destination file and check the status before rescoring.

Read the edited draft beside the original. Check that each number still matches its source and the reader still knows what to do next. Then run the scorer on the edited file.

## What the checker flags

The current score has five categories:

| Category | What it checks |
|---|---|
| Vocabulary | Listed words such as `delve` and `seamless`, including selected word forms. |
| Sentence patterns | Listed constructions such as `not just X, but Y`, stacked hedges and certain self-answering questions. |
| Punctuation | Repeated em dashes or stacked hyphenated compounds within a 220-character window in a sentence, plus semicolon density. |
| Three-item lists | Two specific list patterns that often occur in promotional copy. |
| Possible unsupported proof | Numbers near nouns such as `users` or `customers`. The checker cannot verify the claim. |

The patterns are in [tools/deslop.py](tools/deslop.py). The broader editing
catalogue is in [references/signs-of-ai-writing.md](references/signs-of-ai-writing.md).
Some entries in that catalogue require editorial judgment and have no automated
check.

If a flagged customer count is accurate and you have evidence for it, use:

```bash
python3 tools/deslop.py index.html --allow-proof
```

This option still reports proof matches but removes their score penalty. It
doesn't check the evidence. In this mode, 5/5 can include proof warnings.

## Review beyond the score

Read the draft in the context where someone will encounter it. Check these points
before accepting an edit:

- **Audience and purpose:** Does it answer the reader's likely questions at the
  right level of detail? Explain technical terms where they first matter.
- **Opening:** Does the first paragraph explain the subject or establish a useful
  reason to keep reading? Avoid adding a second hook that delays the explanation.
- **Progression:** Does each sentence build on the previous one? Remove repeated
  metaphors and contrasts that add no information.
- **Claims:** Can you support each factual statement? Describe optional behavior
  with its conditions. For example, a command's failure status only stops a
  workflow if that workflow is configured to act on it.
- **Voice:** Does the wording suit the author and format? Contractions are fine
  where natural. Forced fragments and invented opinions can make the edit worse.

See [references/principles.md](references/principles.md) for more editing guidance
and examples. Never add a statistic or testimonial to make a sentence sound
specific. If information is missing, flag it for the author.

### Limits

The checker uses English patterns and has no language detection. Text in another
language can score 5/5 because those patterns don't match.

It can flag ordinary wording and miss poor writing. It cannot determine who wrote
the text, verify facts or judge whether a hook suits the audience. Use its findings
as prompts for review. A passing score alone doesn't establish writing quality.

## Optional CI check

You can run the checker in continuous integration (CI), the automated checks a
repository runs when code changes. Because a score below 5/5 returns a failure
status, a workflow that runs the command can fail on flagged copy.

This repository's [workflow](.github/workflows/slop.yml) runs the regression tests
and checks both this README and a sample file. Copy it to your repository and set
the file paths you want checked. Blocking a merge or deployment requires your own
repository rules or deployment configuration.

```bash
python3 tools/test_deslop.py
bash tools/test_cleanse.sh
python3 tools/deslop.py README.md
```

## Test an editing prompt

Run `python3 tools/test_preservation.py` to make six live Codex calls with synthetic drafts. It checks a support email, a technical warning and a paragraph with a distinctive voice. Each clean draft should come back verbatim. Each paired draft adds one removable opener and should come back with only that opener removed. The ordinary regression suites run offline.

## Examples and sources

- [Jasper homepage excerpt](examples/jasper-live-run.md): a recorded editing run
  with the commands and output from that run. Scores can change as rules change.
- [Ridgeline Roofing](examples/ridgeline-roofing.md): a longer worked example with
  before-and-after copy. Check any business facts before reusing a line.
- [Source list](references/sources.md): Wikipedia's *Signs of AI writing* and the
  open-source humanizer projects used to assemble the catalogue. The marketing
  guidance also draws on Steve Krug, Daniel Priestley and Alex Hormozi.

Created by Jack Roberts. [Original SlopMonster](https://github.com/ItsssssJack/SlopMonster) · [MIT license](LICENSE).
