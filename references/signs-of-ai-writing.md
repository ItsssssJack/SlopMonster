# Signs of AI writing — the catalogue

[SlopMonster](../README.md) · [Scorer options](../docs/commands.md#score)

Run this from the checkout root to find a passage worth editing:

```bash
python3 tools/deslop.py --lines --text 'We leverage industry-leading materials.'
```

The report points to the vocabulary hit and exits 1. Each of the six groups can cost one point, even when it contains several matches. The lists below include editorial examples beyond what the scorer detects. Use the line in context when deciding what to change. [Scoring patterns](../tools/deslop.py) · [Catalogue sources](sources.md)

## 1 · Vocabulary

![Vocabulary rule card featuring the SlopMonster mascot](../docs/img/rule-1-vocab.png)

The scorer matches some words by root, so `elevate` also catches `elevates`. Other entries such as `crafted` match exactly. A furniture maker can write “we craft furniture by hand” without triggering that word.

**Words to question first**
`delve` · `tapestry` · `testament to` · `underscores` · `seamless(ly)` · `robust` ·
`navigate the landscape` · `in today's fast-paced world` · `it's important to note` ·
`it's worth noting` · `that being said` · `at the end of the day` · `unlock` ·
`supercharge` · `elevate` · `game-changing` · `revolutionise` · `harness the power of` ·
`dive deep` · `myriad` · `plethora` · `realm` · `ever-evolving` · `cutting-edge` ·
`transformative` · `paradigm shift` · `synergy` · `holistic` · `embark`

**Words to check for a specific meaning**
`leverage` · `foster` · `crucial` · `pivotal` · `streamline` · `empower` · `showcase` ·
`curated` · `meticulous` · `compelling` · `innovative` · `comprehensive` · `journey` ·
`solution` · `effortless` · `intuitive` · `world-class` · `best-in-class` · `unleash` · `boost`

On a marketing site the second tier does more damage than the first, because `streamline
your workflow` is the exact sentence every competitor also shipped.

The fix is a **plainer word, not a synonym**. `leverage` does not become `utilise`.
It becomes `use`.

## 2 · Constructions (the shapes)

![Sentence-shape rule card](../docs/img/rule-2-phrases.png)

Look for the setup that makes the reader wait for the actual claim.

| Shape | Example | Fix |
|---|---|---|
| `not just X, but Y` | `It's not just a course, it's a journey` | Cut the first clause, keep the claim |
| `more than just` | `More than just another app` | Same |
| `whether you're X or Y` | `Whether you're a beginner or a pro…` | Name the one reader you mean |
| `that's where X comes in` | `That's where Acme comes in` | State what X does |
| `say goodbye to` | `Say goodbye to guesswork` | Name what replaces it |
| `imagine a…` | `Imagine a world where…` | Show it instead |
| hedged benefit | `helps you to`, `can help you` | Describe the benefit at the certainty the evidence supports |
| stacked hedging | `may potentially`, `could possibly` | Remove redundant hedges while preserving uncertainty |
| self-answering question | `The result? Faster shipping.` | A sentence |

Read adjacent sentences for repeated metaphors and back-to-back hooks. Keep ordinary prose visible when it triggers a finding.

A closing paragraph that repeats the introduction can cost the reader time even when it scores clean. Keep a closing request or deadline that adds something.

## 3 · Punctuation cadence

![Punctuation rule card](../docs/img/rule-3-punctuation.png)

Within a sentence, the scorer examines successive 220-character windows. Two em dashes in one window or four hyphenated compounds in one window trigger the group. The semicolon check covers the whole input. It fires when the count exceeds the larger of three and the character count divided by 1,200 (rounded down).

Read the sentence aloud. If a parenthesis carries the point of the sentence, give it a sentence of its own.

## 4 · Rhythm

![Rule-of-three rhythm card](../docs/img/rule-4-rhythm.png)

The scorer looks for two specific list shapes. Compare `faster, smarter, and better` with `Trusted, reliable and built to last.` The punctuation and length of the items matter. “Inspection, repair and replacement for homes and commercial buildings” describes three real services and passes the rule. Keep the third item when a reader needs it.

## 5 · Invented proof

![Sales and marketing rule card](../docs/img/rule-5-conversion.png)

A phrase such as `10,000+ happy homeowners` puts a number next to a group of people. The regex can identify the claim. Only the author’s evidence can establish whether it is true. Ask for the source before keeping it. Once every flagged claim is supported, the scorer’s `--allow-proof` option keeps these hits visible while allowing the build to pass this group.

The Ridgeline case records the trade details, placeholder figures and revisions behind the cards. [Worked example](../examples/ridgeline-roofing.md)

## 6 · Aphoristic clause-pairing

This rule compares short sentences within the same passage. Three patterns can cost one point between them.

| Finding | What to look for |
| --- | --- |
| `relabel-pairing` | Two speakers give something different labels, as in `Founders call it hustle. Investors call it burn rate.` |
| `ordinal-drumbeat` | One sentence opens with a count. The next adds one more using an ordinal and a verb, as in `Four groups check the copy. The fifth checks the price.` Picking one member of the original set stays clean. |
| `noun-chiasmus` | A clause repeats a noun after an indefinite article, as in `A page that smells of it is a page they stop trusting.` |

The scorer can also print up to five suggestions for review. An `echo-pairing` points to a word shared by adjacent short sentences. A `flat-splice` points to clauses joined by a comma and `and`. Both suggestions carry zero points. Read the second clause for a detail the reader needs before cutting it. [Rule implementation](../tools/slopmonster/clause_pairing.py) · [Original contribution](https://github.com/ItsssssJack/SlopMonster/pull/14)

## After the tells are gone

Removing tells leaves clean, dead copy. Put a person back in:

- Use a specific number, name or date when the draft supplies one. A measured time can replace a vague promise about speed.
- Vary sentence length where it helps the reader follow the thought.
- Keep a personal opinion or trade detail the author actually supplied.
- Use the reader's words when the source includes them. Preserve quoted wording.

Use the [editing principles](principles.md) to review the opening and progression of the complete draft.
