# SlopMonster

![The five SlopMonster mascots in a line-up, one for each rule it scores you on](docs/img/hero.png)

**Turn AI-written copy into copy a human would ship.**

AI writing has a smell. `delve`, `seamless`, `unlock`, `it's not just a tool, it's a
journey`. Readers catch it now, and a page that smells of it is a page they stop
trusting.

Most tools that fix this are built on the same public research. This one adds the two
things the others skip.

**It scores your copy out of 5 and it can fail your build.** No opinions, no vibes, just
patterns. Developers call this a linter. Everyone else can call it a checker that will
not let you ship.

**A fresh Codex pass edits your rewrite.** The wrapper gives the new session the draft and editing instructions, then returns its final copy. Use the scorer on its own when you only need a review.

Works on English landing pages, READMEs, emails and scripts.

## The loop

1. Score the original and inspect the flagged lines.
2. Rewrite the passages that make the reader work. Keep concrete details the author can support.
3. Run the independent edit and check the result against the source.
4. Score the finished copy. The build gate requires 5/5. If an edit would change the meaning, keep the wording and explain the remaining hit.

## Receipts, not claims

A real run on seven verbatim sentences of Jasper.ai's live homepage (29 Aug 2026):

| | score |
|---|---|
| Their copy, as fetched | **3/5** — `unlock`, `empower`, four rule-of-three lists |
| After one pass through this loop | **5/5** — meaning intact, length within 10%, nothing invented |

Every command and its exact output: [`examples/jasper-live-run.md`](examples/jasper-live-run.md).
Their copy is quoted for criticism and remains theirs; the MIT licence below covers this
repo's own code and prose.

## Quick start

```bash
git clone https://github.com/3pepe3/SlopMonster && cd SlopMonster

# score anything
python3 tools/deslop.py --text "It's not just a tool, it's a game-changing journey."
# → score 3/5, names both tells, exits 1

# score the body copy in an HTML file
python3 tools/deslop.py index.html --view hero  # just the element with id="hero"
python3 tools/deslop.py index.html

# score a markdown file (skips code spans, fenced blocks and struck-through text)
python3 tools/deslop.py README.md

# cleanse a draft with a fresh Codex pass, then re-score
tools/cleanse.sh draft.md > cleansed.md && python3 tools/deslop.py cleansed.md

# your numbers are real and you can evidence them? stop the proof rule blocking the build
python3 tools/deslop.py index.html --allow-proof

# changed a regex? this is what catches a silently half-blind catalogue
python3 tools/test_deslop.py
```

Use `-` to read plain text from stdin. Add `--markdown` to score Markdown from stdin, a literal, or a file with another extension. Files ending in `.txt` use plain text and `.md` uses Markdown. Other files use the HTML parser. It skips scripts, styles, templates, the document head and elements carrying the HTML `hidden` attribute. For a scoped check, use an explicit closing tag. CSS visibility and JavaScript-rendered content require a browser.

Run `python3 tools/deslop.py --help` for the options. Exit 0 means 5/5. Exit 1 means a rule fired. Exit 2 means an input or usage error. The catalogue covers English. Five points means the scorer saw no blocking patterns in that input. Authorship and factual accuracy require other evidence.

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

## What the scorer hunts

Five groups. Trip one and you lose a point. Below 5/5 the command exits red, so a build can
stop on it.

Four groups strip the AI accent. The fifth flags numeric claims for the author to verify.

Every before and after below is a real line from the Ridgeline Roofing build. Struck
through is what the first draft said. Bold is what shipped. The full record:
[`examples/ridgeline-roofing.md`](examples/ridgeline-roofing.md).

Every specimen on this page sits in `code formatting` or is struck through. That is not
decoration. A literal is not copy, so `deslop.py` skips both when it reads a `.md` file,
which is how this README passes the scorer it documents.

![Rule 1, AI vocabulary: delve, leverage, seamless, unlock](docs/img/rule-1-vocab.png)

**1. AI vocabulary.** Words that turn up far more in AI writing than in human writing.

There are two lists and they work differently.

The first list is matched by root. So `elevate` also catches `elevates`, `elevated` and
`elevating`. This matters more than it sounds. Sales pages are written in the third person.
`Acme elevates your workflow` is the commonest form of the word, and exact matching
walked straight past it.

The second list holds words that have an honest everyday meaning too. `crafted`, `harnessing`,
`landscape`, `journey`. Those are matched word for word instead. So "we craft furniture by
hand" stays clean, though a literal use of a listed word can still be flagged.

The fix is a plainer word. Not a posher synonym for the same idea.

> ~~We leverage industry-leading materials to deliver unparalleled protection.~~
> **We source materials from manufacturers who test for wind, hail and sun.**
> `leverage`, `deliver`, `unparalleled`. Every one of them means nothing and costs a line.

![Rule 2, AI constructions: "not just a tool, it's a journey"](docs/img/rule-2-phrases.png)

**2. AI constructions.** This group catches sentence shapes, not single words.

A shape is a pattern you can fill with anything. `not just X, but Y` is the loudest one in
English right now. Once you see it you cannot stop seeing it.

There are 17 shapes in the list. Things like `that's where X comes in`, `say goodbye to`
and `whether you're X or Y`, stacked hedges such as `could potentially`, and questions
the writer then answers themselves.

Both the short and long forms are checked, "it's" and "it is". Formal register is not a
clever disguise. It is the default thing a model writes.

Shapes are worth more than words, because a page can pass a vocabulary check and still read
like a machine wrote it.

> ~~Not just a roof, but peace of mind.~~
> **A written scope and a fixed number before anyone climbs a ladder.**
> The shape promises a reveal, then hands you an abstraction.

![Rule 3, punctuation cadence: two em dashes in one sentence](docs/img/rule-3-punctuation.png)

**3. Punctuation cadence.** Two em dashes inside one sentence.

One dash in a paragraph is punctuation. Three is a tic. Models reach for them at roughly
three to five times the human rate.

The check only looks inside a 220 character window, and that limit is doing real work.
Interface text has no full stops. Nav items, buttons and labels all run together, so a
naive sentence split treats a whole page as one sentence and the rule then fires on
everything. A scorer that cries wolf gets switched off, so the window stays.

Four hyphenated compounds in a single window also trigger this rule.

The semicolon check fires when the count exceeds the larger of three or one per 1,200
characters (rounded down). Two semicolons in a long technical document is a style, not a tell.

> ~~Our team — trained, certified and local — is ready to help.~~
> **Thirty-eight on the crew, factory-trained for every material we install.**
> The dashes were hiding the fact that the sentence had no information in it.

![Rule 4, rule-of-three rhythm: "faster, smarter, and better"](docs/img/rule-4-rhythm.png)

**4. Rule-of-three rhythm.** Three items in a row. `faster, smarter, and better`.

Three adjectives is a rhythm, not an argument. One tricolon is rhetoric. Three of them on a
page is a machine. A tricolon is just the posh name for a three-item list.

This check is deliberately narrow, and only two shapes fire it. With the Oxford comma it
needs three single words. Without it, the third item has to be a short phrase that ends the
clause.

The narrowness is the point. "Inspection, repair and replacement for homes and commercial
buildings" is three real things a roofer does, and it scores clean. Flagging that would be
crying wolf, and the next person would turn the scorer off.

> ~~Trusted, reliable and built to last.~~
> **Six nails per shingle, every shingle.**
> One specification beats three adjectives every time. Nobody invents a line like that,
> because invented copy does not know it.

![Rule 5, sales and marketing: the rewrite built on Krug, Priestley and Hormozi](docs/img/rule-5-conversion.png)

**5. Sales & marketing.** The first four rules get the robot out. This one asks the harder
question. Does the line sell anything?

Clean copy that says nothing is still a dead page. Two things run here.

**The hard rule: never invent proof.** No customer counts, no testimonials, no ratings the
business has not earned. The scorer flags any number sitting next to a people-noun, like
`10,000+ happy users`. It is deliberately trigger-happy. A false alarm costs you ten
seconds. A miss puts a claim on your site that you cannot back. If your number is real and
you can evidence it, `--allow-proof` drops it to a warning and still prints the hits.

Fake proof is a sales failure before it is a writing failure. Nobody buys from a page they
have caught lying.

> ~~Loved by 10,000+ happy homeowners.~~
> **Project names and photography are placeholders. Swap in your own jobs before this goes live.**
> Say the slot is empty. It reads as confidence, not weakness.

> ~~The area's most trusted roofing experts.~~
> **Roofing, and only roofing, since 2001.**
> "Most trusted" cannot be checked, so the reader discounts it. A date cannot be argued with.

**Where the lines come from.** Four sources. If a sentence cannot name its source, it does
not go on the page.

1. **What the trade actually does.** The strongest source by a mile. "Six nails per
   shingle" is a real specification with a real failure mode behind it.
2. **What the customer already fears.** That the price will move. That the yard will be
   wrecked. That they are being sold a whole roof for a flashing problem.
3. **What the competition will not say.** Refusals travel further than promises. "We do not
   do overlays" positions you and disqualifies the wrong customer in one line.
4. **The lines that were already good.** "From first call to final nail" arrived written in
   the wireframe and beat every rewrite. It stayed.

**The named work behind the rewrite:**

| Who | What this takes |
|---|---|
| **Steve Krug**, *Don't Make Me Think* (2000) | every line the reader has to decode is a line they skip |
| **Daniel Priestley**, pitch order | open on the problem and the insight, never the product |
| **Alex Hormozi**, the offer side | named pain, checkable specificity, proof you actually own |

Those three plus the category benchmark become five working principles, each with a real
before and after: [`references/principles.md`](references/principles.md).

## A full worked example

The Ridgeline Roofing build: a Lorem-ipsum wireframe to a shipped site, with every
headline's before → after, the six tells caught in first drafts, and the verify-or-mark
pass on every number. This is the file that teaches:
[`examples/ridgeline-roofing.md`](examples/ridgeline-roofing.md).

## The one hard rule

**Never invent proof.** No user counts, no testimonials, no ratings you have not earned.
If a claim needs evidence, flag it in the notes. The lift
from a fabricated number is smaller than the lift from real specificity, and it is the
one mistake with no route back.

And this skill will never claim to "beat AI detectors". Detectors are noise. The target
is a human reader's gut.

This file passes its own scorer. `python3 tools/deslop.py README.md` scores **5/5**, and
it is the same catalogue and the same regexes that score your landing page. Nothing was
softened to get there. The specimens are marked as literals, in `code` or struck through,
and the prose around them had to be written clean like anything else.

## What this is built on

All sources named in [`references/sources.md`](references/sources.md):
Wikipedia's *Signs of AI writing* (WikiProject AI Cleanup) as the canonical catalogue,
plus four MIT-licensed open-source humanizers: `blader/humanizer`,
`harshaneel/humanize`, `lguz/humanize-writing-skill`, `haidrrrry/humanize-ai-writing`.
The rewrite principles come from Krug, Priestley and Hormozi. Detector-bypass repos are
deliberately excluded.

## Test an editing prompt

Run `python3 tools/test_preservation.py` to make six live Codex calls with synthetic drafts. It checks a support email, a technical warning and a paragraph with a distinctive voice. Each clean draft should come back verbatim. Each paired draft adds one removable opener and should come back with only that opener removed. The ordinary regression suites run offline.

## Repo map

```
SKILL.md                            the agent skill — the whole loop as instructions
tools/deslop.py                     the scorer. stdlib, no deps, exits red below 5/5
tools/test_deslop.py                regression suite for the five scoring rules
tools/copy_input.py                 prose extraction and source line mapping
tools/editorial.py                  source comparison and SEO reports
tools/reader.py                     blind reading and comparison with a brief
tools/resume_export.py              PDF and DOCX reading order and reference checks
tools/codex_pass.py                 bounded Codex process and final-message handling
tools/test_review.py                offline export, reader and claim-change checks
tools/test_editorial.py             offline CLI tests for the editorial reports
tools/test_preservation.py          optional live check, six fresh Codex edits
tools/cleanse.sh                    shell entry point for the independent Codex edit
tools/cleanse.py                    runs Codex and separates the final copy from notes
tools/test_cleanse.sh               offline tests for the wrapper and its exit codes
.github/workflows/slop.yml          the build gate, ready to copy
prompts/cleanse.txt                 the exact instruction the cleanse model gets
references/signs-of-ai-writing.md   editorial examples for the five scoring groups
references/principles.md            the five rewrite principles, each with a real pair
references/sources.md               every source this stands on
examples/ridgeline-roofing.md       full site build, every line before → after
examples/jasper-live-run.md         unedited live run: 3/5 → 5/5 on a real page
```

MIT. Same as the humanizers it stands on.
