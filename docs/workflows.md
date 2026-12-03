# Review a draft for its reader

[SlopMonster](../README.md) · [Command reference](commands.md)

Start with the decision the reader needs to make. A recruiter needs evidence for a requirement. An email recipient needs to know what to do. Someone arriving from search needs an answer to a question. The same phrase count can mean something different in each draft.

## Job application

Work from the repository root with the posting saved as UTF-8 text. Use the actual PDF or DOCX you plan to submit. If you have the editable source, include it in the extraction check.

```bash
python3 tools/deslop.py export resume.pdf --source resume.md > recovered.txt
python3 tools/deslop.py align posting.txt recovered.txt --keyword 'PostgreSQL' --keyword 'incident response'
```

Read the recovered text top to bottom before using the excerpts. A warning about columns is a reason to check whether the job title still sits next to the correct bullet. Compare the posting’s required skills first, then its preferred ones.

If the résumé says “Migrated the billing database to Postgres,” using the posting’s spelling “PostgreSQL” is a faithful edit. That same line gives no evidence that the candidate led incident response. Leave unsupported experience out. Employers use different screening systems. Greenhouse, for example, documents exact keyword filters and a separate matching feature that recognizes related terms. [Keyword filters](https://support.greenhouse.io/hc/en-us/articles/27104809835291-Talent-Filtering) · [Talent Matching](https://support.greenhouse.io/hc/en-us/articles/41396009937307-Talent-Matching)

To check what a fresh reader takes away, run the following with a working Codex CLI. Look for a quote that identifies the candidate’s own work and another that supports the outcome. An *unclear* result can be the accurate reading of the résumé.

```bash
python3 tools/deslop.py reader job resume.pdf --brief posting.txt
```

## Email

A style score can miss a changed commitment. Try this offline example from the repository root. It uses a temporary directory for the two drafts.

```bash
work=$(mktemp -d)
printf '%s\n' 'Ada, please send the invoice by Friday.' > "$work/original.txt"
printf '%s\n' 'Ada, please send the invoice by Monday.' > "$work/edited.txt"
python3 tools/deslop.py compare "$work/original.txt" "$work/edited.txt"
```

Both sentences are plain English. The comparison exits 1 and prints `calendar terms: friday → monday` underneath the two source lines. Check the original request before choosing which date to send.

For an editorial reading in Codex, give the skill the request and your draft:

```text
Use $slopmonster to review my reply against the original email. Quote the sentence
that tells the recipient what to do. Check the deadline against the request.
```

The `reader email` command can run the blind reading independently. With a brief it checks the first reader’s answers against the request. [Inputs and exit codes](commands.md#test-a-reader)

## Blog post

Run this from the checkout root to measure a short HTML sample without a model call:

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
