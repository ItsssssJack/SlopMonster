# Where this comes from

[SlopMonster](../README.md) · [Illustrated catalogue](signs-of-ai-writing.md)

Jack Roberts created SlopMonster. This fork retains the MIT copyright notice and the original mascot artwork. [Original repository](https://github.com/ItsssssJack/SlopMonster) · [Licence](../LICENSE)

## The canonical document

The catalogue draws on examples collected by Wikipedia’s WikiProject AI Cleanup. The scorer implements selected patterns and the skill uses others as prompts for a closer reading. [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)

## The open-source humanizers (all MIT)

The original project credits four humanizers for parts of its editing method.

| Project | Contribution |
| --- | --- |
| [blader/humanizer](https://github.com/blader/humanizer) | Categories of promotional wording, vague attribution and structural repetition. |
| [harshaneel/humanize](https://github.com/harshaneel/humanize) | Research trail behind the discussion of punctuation and cadence. |
| [lguz/humanize-writing-skill](https://github.com/lguz/humanize-writing-skill) | Three editing passes and a vocabulary list organized by priority. |
| [haidrrrry/humanize-ai-writing](https://github.com/haidrrrry/humanize-ai-writing) | The portable prompt approach used for a manual edit. |

## The copywriting principles

- **Steve Krug**, *Don't Make Me Think* (2000) — principle 1.
- **Daniel Priestley** — pitch order: problem and insight before product. Principle 2.
- **Alex Hormozi** — the offer-side version of the same argument: named pain, checkable
  specificity, proof you actually own. Principles 2, 3 and the never-invent-proof rule
  rhyme with his playbook.
- **The category benchmark**: before rewriting a page, read the five best live pages in
  its category and quote their headlines verbatim. The bar is what the reader has already
  seen, not what sounds nice in isolation.

## The cleanse pass

The independent edit passes the draft to a fresh Codex process. Its instructions preserve concrete claims and the author’s voice. Compare the result against the original before using it. [Editing prompt](../prompts/cleanse.txt) · [Cleanse command](../docs/commands.md#cleanse-a-draft)
