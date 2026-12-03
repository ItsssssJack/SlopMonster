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

## Editorial guidance

Steve Krug's *Don't Make Me Think* informs the emphasis on making information easy
to understand. The original marketing examples drew on Daniel Priestley's
problem-first pitch order and Alex Hormozi's work on offers and supporting claims.

[principles.md](principles.md) applies that guidance according to the document's
purpose. A README should explain the project early. A sales page may need to
establish a customer problem before describing the offer. Neither approach calls
for invented evidence.

## Contributions to this fork

Ben George identified repeated clause patterns that passed the original five rules. Ryan Bundy contributed the sixth rule. The fork adapts it to report source lines and respect paragraph boundaries. [Issue #10](https://github.com/ItsssssJack/SlopMonster/issues/10) · [PR #14](https://github.com/ItsssssJack/SlopMonster/pull/14)

Rishabh Rawat proposed the five checks for spoken scripts. The fork implements those checks and adds rehearsal comparison and caption export. Local transcription uses faster-whisper. [Issue #17](https://github.com/ItsssssJack/SlopMonster/issues/17) · [faster-whisper](https://github.com/SYSTRAN/faster-whisper) · [Recording guide](../docs/spoken-scripts.md)

## The cleanse pass

The independent edit passes the draft to a fresh Codex process. Its instructions preserve concrete claims and the author’s voice. Compare the result against the original before using it. [Editing prompt](../prompts/cleanse.txt) · [Cleanse command](../docs/commands.md#cleanse-a-draft)
