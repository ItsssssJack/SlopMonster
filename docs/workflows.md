# Review a draft for its reader

[SlopMonster](../README.md) · [Command reference](commands.md)

Paste the **Codex prompts** into a chat with the skill installed. The email and blog samples include their own drafts. The job example uses files from your workspace. Run **terminal commands** from the SlopMonster checkout, substituting paths to your own files. To try all three local checks with sample inputs, run `bash examples/try-workflows.sh`. [Install the skill](../README.md#install-as-a-codex-skill) · [Demo script](../examples/try-workflows.sh)

## Job application

A **CV or resume** lists your work experience, education and skills. Save the job posting as `posting.txt` and put it alongside the PDF or Word file you plan to send. This example calls the file `cv.pdf`.

**Codex prompt**

```text
Use $slopmonster to review cv.pdf against posting.txt. Read the text
extracted from the PDF. Are my contact details there? Is each job title
still next to the right dates and bullet points?
For each required skill, quote the posting and the closest evidence in my CV.
List missing evidence separately. Suggest wording I can support.
```

**Terminal commands**. If you also have the editable text, supply it as `cv.md`. Otherwise omit `--source cv.md`. Open the recovered text before interpreting the keyword matches.

```bash
python3 tools/deslop.py export cv.pdf --source cv.md > recovered.txt
python3 tools/deslop.py align posting.txt recovered.txt --keyword 'PostgreSQL' --keyword 'incident response'
```

Read the recovered text top to bottom before using the excerpts. A warning about columns is a reason to check whether the job title still sits next to the correct bullet. Compare the posting’s required skills first, then its preferred ones.

If the CV says “Migrated the billing database to Postgres,” using the posting’s spelling “PostgreSQL” is a faithful edit. That same line gives no evidence that the candidate led incident response. Leave unsupported experience out. Employers use different screening systems. Greenhouse, for example, documents exact keyword filters and a separate matching feature that recognizes related terms. [Keyword filters](https://support.greenhouse.io/hc/en-us/articles/27104809835291-Talent-Filtering) · [Talent Matching](https://support.greenhouse.io/hc/en-us/articles/41396009937307-Talent-Matching)

To check what a fresh reader takes away, run the following with a working Codex CLI. Look for a quote that identifies the candidate’s own work and another that supports the outcome. An *unclear* result can be the accurate reading of the CV.

```bash
python3 tools/deslop.py reader job cv.pdf --brief posting.txt
```

## Email

**Codex prompt**

```text
Use $slopmonster to rewrite my reply. Put the request first and keep the
deadline from the original email. Return the reply, then flag any change
you made to the date.
Original email: Ada needs to send the invoice by Friday.
My draft: Just circling back here. Ada, could you send the invoice by Monday?
```

A reply you could send is “Ada, could you send the invoice by Friday?” The note should tell you that the draft said Monday and the original request said Friday.

**Terminal commands**. A style score can miss a changed commitment. Try this offline example from the repository root. It uses a temporary directory for the two drafts.

```bash
work=$(mktemp -d)
printf '%s\n' 'Ada, please send the invoice by Friday.' > "$work/original.txt"
printf '%s\n' 'Ada, please send the invoice by Monday.' > "$work/edited.txt"
python3 tools/deslop.py compare "$work/original.txt" "$work/edited.txt"
```

Both sentences are plain English. The comparison exits 1 and prints `calendar terms: friday → monday` underneath the two source lines. Check the original request before choosing which date to send.

The `reader email` command can run the blind reading independently. With a brief it checks the first reader’s answers against the request. [Inputs and exit codes](commands.md#test-a-reader)

For a complete handoff example, follow the two versions through the style scorer and the deadline comparison. [Review an edit](review-and-ci.md#work-through-a-handoff-email)

## Blog post

**Codex prompt**

```text
Use $slopmonster to review this blog opening for the search phrase
“roof repair”. Give the phrase count and tell me where it appears.
Does the text answer someone asking when to call for a repair?
Suggest one edit using only information in the draft.
Draft (Markdown):
# Roof repair
## When to call
If you see water dripping through the ceiling, call for roof repair.
```

The phrase appears in the main heading and once in the last sentence. Read that sentence before adding another mention. It already gives the reader a reason to call.

**Terminal command**. Run this from the checkout root to measure a short HTML sample without a model call:

```bash
python3 tools/deslop.py seo - --format html --keyword 'roof repair' <<'HTML'
<html><head><title>Roof repair</title></head><body>
<h1>Roof repair</h1><p>Book roof repair today.</p><h2>Call us</h2>
</body></html>
HTML
```

The body has eight words. The phrase occurs twice, so it has 25 matches per 100 words and covers 50% of the words. It appears in the title and H1. The H2 contains other text, and the HTML has no meta description. Those percentages reflect the small sample. They give no target for a full article.

For a real draft, choose a phrase from the brief. Check whether the opening answers the question behind it. If the heading is vague, name the subject there. If a paragraph reads awkwardly, try cutting a repetition. Google recommends using readers’ terms in prominent places and identifies unnatural repetition as keyword stuffing. [Search Essentials](https://developers.google.com/search/docs/essentials) · [Keyword stuffing guidance](https://developers.google.com/search/docs/essentials/spam-policies#keyword-stuffing)

```bash
python3 tools/deslop.py seo article.md --keyword 'roof repair'
python3 tools/deslop.py reader blog article.md
```

The second command uses Codex. Read the passage it quotes as the answer. If the article only introduces the topic, that is the part to revise.
