---
name: slopmonster
description: Review or rewrite English copy that sounds generic or machine-written. Use for “de-slop this,” “humanize this,” or “does this sound like AI?” across emails, landing pages, READMEs and scripts. Use for comparing drafts, tailoring a résumé or cover letter to a job posting, aligning an email with a request, reviewing keyword placement, running a blind reader test, or checking text recovered from a PDF or DOCX résumé. Use for spoken-script review, rehearsal comparison, timed subtitles and local Whisper setup.
---

# SlopMonster

Match the job to the request. For a review, score the supplied copy and point to the lines that deserve an edit. For a rewrite, return a complete draft in the author's register. If the user asks for copy only, omit the editing notes.

Open the [command reference](docs/commands.md) for arguments and supported formats. It also explains each exit code. The [worked examples](docs/workflows.md) pair Codex prompts with terminal commands for each audience.

## Score the draft

Resolve tool paths relative to this skill’s directory and draft paths relative to the user’s working directory. Send pasted copy through stdin. Use Markdown mode for pasted Markdown so code samples stay out of the score.

```bash
python3 tools/deslop.py --lines -             # pasted English prose
python3 tools/deslop.py --lines --markdown -  # pasted Markdown
```

[The scorer](tools/deslop.py) deducts a point for each of six English pattern groups that fires. Exit 0 means 6/6, exit 1 means a group fired and exit 2 means the input could not be scored. Advisory findings do not deduct a point. Cite the line where a finding begins. Use `--allow-proof` only after verifying every flagged numeric claim. For other languages, give an editorial reading and skip the English score. A style score cannot establish authorship.

## Edit the copy

Identify who will read the draft, where it will appear and what they need to learn or do. Ask for context only when the answer would change the edit. Read the opening and adjacent sentences together. Cut a second hook that delays the explanation, and keep each sentence that develops it. Never hide ordinary prose in code formatting to raise the score.

1. **Find the line that costs the reader effort.** Quote it in a review. In a rewrite, replace an empty claim with the action or detail the source already gives. The [editing catalogue](references/signs-of-ai-writing.md) covers vocabulary and sentence shapes. The [worked principles](references/principles.md) cover audience, progression, evidence and voice.
2. **Protect what the reader relies on.** Keep facts and qualifications in context. Preserve technical terms and direct quotes along with the commitments and next steps. Keep the links and markup intact, including code and placeholders. Keep lines that already work. Never supply an anecdote, opinion or number on the author's behalf. Flag missing evidence in the notes.
3. **Read for voice.** Keep the register appropriate for the reader. A short support email may need only one cut. A list of three actual requirements still needs all three.

## Check the rewrite

For the independent pass, send the revised draft through [the cleanse wrapper](tools/cleanse.sh). It runs [the editing prompt](prompts/cleanse.txt) in a fresh Codex invocation. Set `original_file` to the original path and `edited_file` to a **new** output path. Supply the revision on stdin for the first command.

```bash
tools/cleanse.sh - > "$edited_file"
```

Check the exit status before using the output. Success writes copy to stdout and notes to stderr. If the notes marker is missing, inspect the tail for commentary. Exit 124 means timeout. Exit 127 emits a prompt for manual use.

```bash
python3 tools/deslop.py compare "$original_file" "$edited_file"
```

Inspect the changed passages on exit 1. Look for lost qualifications, stronger ownership or a team result attributed to one person. Even on exit 0, read the closing request and check that the argument survived. Restore lost detail and score the exact copy being returned in its original format. Put the copy first. If notes are wanted, keep them to five items or fewer.

## Tailor a draft to its reader

Read the brief and draft first. For a PDF or DOCX résumé, use `python3 tools/deslop.py export "$resume_file"` to inspect its recovered reading order. Add `--source "$source_file"` to check headings and contact details, or repeat `--expect` for phrases in their intended order. Use stdout for alignment. Review the warnings on stderr before relying on that text. Choose the phrases that carry actual requirements or reader intent. Use `python3 tools/deslop.py align "$brief_file" "$draft_file" --keyword 'target phrase'` to see excerpts from both. Repeat `--keyword` for more terms. A missing literal match is a cue to look for an equivalent expression. A literal match still needs context.

- **Job application.** Pull the role and required skills from the posting, then review preferred skills separately. For each requirement, identify a specific project or responsibility in the résumé or the candidate’s supplied background. Use the posting’s wording where that evidence supports it. If the résumé says “Postgres” and describes a migration, “PostgreSQL” is a faithful edit. A database migration alone does not establish experience with PostgreSQL. Surface genuine gaps in the notes. Preserve dates, seniority and the candidate’s role in each outcome.
- **Email.** Take the subject and requested action from the original message or brief. Use the recipient’s term for the project where it helps them recognize the thread. Check the reply for the answer, who acts next and any deadline the source actually gives. Repeating the project name in every paragraph serves little purpose.
- **Blog post.** Identify the question behind the search phrase. Read the opening for an answer and the relevant section for evidence or instructions. Use the keyword report below to inspect title and heading placement. Keep an existing title if it describes the article clearly.

## Set up the skill or local transcription

When someone wants to pick features in a terminal, give them the [interactive installer](tools/install_tui.py) command from a checkout containing it.

```bash
python3.12 tools/install_tui.py
```

The Codex skill and audio setup can be selected independently. Review shows the model sizes and install destinations. For a test alongside an existing install, follow the [isolated setup example](docs/releases.md#try-the-installer-in-isolation). For scripted audio setup, use the [Whisper installer](tools/setup_whisper.py). Repeat `--model` for several models. Apply the requested language to compatible models or omit it to use each model’s default. When working from the fork’s v0.1.0 archive, use its [manual audio instructions](docs/spoken-scripts.md#set-up-audio-from-v010).

## Review speech and recordings

For an English voiceover, run `python3 tools/deslop.py speech` with the script path or stdin. Preserve the speaker’s intended line breaks. Quote the passage and explain what to listen for. For an audio take, use the audio environment’s Python to run `transcribe` with the local model. Use `rehearsal` to compare the timed words with the script, then quote the timestamp for any changed commitment. For subtitles, use `captions` on a corrected copy of the word-timed transcript. [Recording workflow and examples](docs/spoken-scripts.md)

## Test what a reader can recover

When asked for a reader test, run `python3 tools/deslop.py reader job "$draft_file"` for a résumé, or select `email` or `blog` for those audiences. Use the actual PDF or DOCX when that is what the employer receives. Add `--brief "$brief_file"` when a source brief exists. Keep the first pass blind to the brief and drafting conversation.

Report the answer and quote that most affect the user's decision. An unclear answer can reveal missing information or a question the author deliberately leaves open. Check the evidence before suggesting an edit. A second-pass conflict calls for reading the two quoted passages together.

## Review keywords for search

When the user asks for an SEO review, run `python3 tools/deslop.py seo "$draft_file"`. Add a repeatable `--keyword 'search phrase'` for terms from the brief. If the user supplies no targets, use the frequency report and label any suggested phrases as editorial suggestions. Search volume and competition require separate data.

For pasted Markdown, use `python3 tools/deslop.py seo - --format markdown`. Report the body count and relevant placements. Occurrences per 100 words measures repetition. Word coverage counts every word in the matched phrase. Suggest an edit where the page title or heading could name the subject more clearly. Preserve natural wording and factual claims when a phrase would fit poorly.
