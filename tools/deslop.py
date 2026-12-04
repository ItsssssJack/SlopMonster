#!/usr/bin/env python3
"""Score English prose in HTML, Markdown and plain text. See --help for inputs."""
import argparse
from pathlib import Path
import re
import sys

from slopmonster import __version__
from slopmonster.clause_pairing import clause_pairing
from slopmonster.copy_input import located_text, markdown_body, markdown_content, markdown_prose, normalise, parse_page, visible_text
from slopmonster.editorial import align_cli, compare_cli, seo_cli
from slopmonster.recording import captions_cli, rehearsal_cli, transcribe_cli
from slopmonster.speech import speech_cli
from slopmonster.reader import reader_cli
from slopmonster.resume_export import export_cli

# ── the catalogue ────────────────────────────────────────────────────────────
# Grouped by why they are a tell, because the fix differs per group.

# Matched by root, so every inflection fires: `elevate` also catches elevates,
# elevated, elevating, elevation. Landing-page copy is written in the third
# person ("Acme elevates your workflow"), so exact-string matching missed the
# single most common surface form of every word here.
VOCAB = [
    'delve', 'leverage', 'seamless', 'elevate', 'robust', 'unlock', 'unleash',
    'empower', 'streamline', 'cutting-edge', 'state-of-the-art', 'game-changer',
    'game-changing', 'revolutionize', 'revolutionise', 'transformative',
    'transformation', 'innovate', 'holistic', 'synergy', 'synergies', 'paradigm', 'bespoke',
    'meticulous', 'tapestry', 'testament', 'beacon', 'unparalleled', 'supercharge',
    'turbocharge', 'effortless', 'next-level',
    # second tier: fine once in a long page, damning in every section
    'pivotal', 'foster', 'showcase', 'compelling', 'intuitive', 'world-class',
    'best-in-class',
]

# Words with an ordinary literal sense — "we craft furniture", "harness the
# horse", "the landscape of the valley". Matched exactly, never by root, so the
# innocent use survives and only the marketing inflection is caught.
VOCAB_EXACT = [
    'crafted', 'curated', 'harnessing', 'harness the power', 'journey', 'realm', 'landscape',
    'navigate the', 'in the world of', "in today's", 'ever-evolving', 'fast-paced',
    'look no further', 'dive in', "let's dive", 'deep dive', 'embark',
    'unlock the power', 'buckle up', 'the secret sauce', 'level up',
]


def _root_pattern(word):
    """A regex matching `word` and its inflections.

    Strip a trailing e/ed/ing/ly to get the root, then allow the suffixes back.
    The bare `e?` alternative is load-bearing: without it, stripping the `e` from
    `elevate` leaves `elevat`, which no longer matches the base form itself.
    """
    root = re.sub(r'(ed|ing|ly|e)$', '', word)
    if len(root) < 4:                     # too short to stem safely
        return rf"(?<!\w){re.escape(word)}(?!\w)"
    return rf"(?<!\w){re.escape(root)}(?:e|es|ed|ing|ion|ions|ional|ive|al|ally|s|ly|ness)?(?!\w)"

# Negated "just/only/merely/simply", in either register.
#
# `\bnot\b` cannot match inside `isn't` — there is no standalone `not` token there — so
# an uncontracted-only pattern misses every contracted form, which is the register a
# model reaches for when it is trying hardest to sound human. Matching the `n't` suffix
# covers isn't / aren't / wasn't / doesn't / don't / won't / can't without enumerating
# them. Straight and curly apostrophes both.
_NEG_JUST = r"(?:\bnot|n['’]t)\s+(?:just|only|merely|simply)\b"

# The Y clause of the swap, reached across a comma or a single full stop. It is not
# always a copula — "it doesn't just park you, it GETS you there" is the same move — so
# this takes a pronoun subject and lets any verb follow. The punctuation carries the
# precision: "It's not just about money." has no Y clause and stays clean, and so does
# "Do not just take my word for it."
_XY_TAIL = r"[^!?]{0,80}?[,.]\s*(?:it|this|that|they|we|you|he|she|i)\b"

PHRASES = [
    # constructions, not words — these are the loudest tells
    # The contracted and uncontracted forms both matter: formal register is not an
    # adversarial rewrite, it is the default thing a model emits.
    (_NEG_JUST + r"[^.!?]{0,80}\bbut\b", "the 'not just X, but Y' construction"),
    (_NEG_JUST + _XY_TAIL, "the 'not just X, it's Y' construction"),
    (r"\bwhether you(?:'?re| are)\b[^.!?]{0,40}\bor\b", "the 'whether you're X or Y' opener"),
    (r"\bmore than just\b",                        "'more than just'"),
    (r"\b(that|this)(?:'?s| is) where\b[^.!?]{0,30}\bcomes? in\b", "'that's where X comes in'"),
    (r"\bsay goodbye to\b",                        "'say goodbye to'"),
    (r"\bimagine (a|an|the)\b",                    "the 'imagine a…' opener"),
    (r"\bin conclusion\b|\bto sum up\b",           "essay-summary phrasing"),
    (r"\bwhen it comes to\b",                      "'when it comes to' filler"),
    (r"\bat the end of the day\b",                 "'at the end of the day'"),
    (r"\bthe key is\b|\bthe truth is\b",           "throat-clearing opener"),
    (r"\bhelps? you to\b|\bcan help you\b",        "hedged benefit ('helps you to…')"),
    (r"\bmay potentially\b|\bcould potentially\b|\bmight possibly\b", "stacked hedging"),
    (r"\bvery unique\b|\bquite literally\b",       "intensifier padding"),
    # Openers and self-answering questions. Cheap literals, near-zero false
    # positives, and they cover the register a pure vocabulary list cannot see.
    (r"\bhere'?s the thing\b|\blet'?s break (it|this) down\b|\bthe best part\b",
                                                   "throat-clearing opener"),
    (r"\bready to get started\b|\blet'?s get started\b", "boilerplate CTA"),
    (r"\bthe (result|answer|catch|kicker|upshot)\?\s", "self-answering question"),
]

# Invented social proof. Deliberately broad: this is the one mistake with no
# route back, so recall matters more than precision. If your number is real and
# you can evidence it, pass --allow-proof and the rule drops to advisory.
# Hyphenated compound modifiers. One is ordinary English: "a 25-year warranty".
# Four in a sentence is a model reaching for authority it has not earned, and the
# giveaway is that they stack in front of one noun: "our industry-leading,
# context-aware, best-in-class, AI-powered platform". The floor is high on purpose.
# Real trade copy runs one to three per hundred words, and stacked slop runs sixty.
COMPOUND = re.compile(r'\b[a-z]{2,}-[a-z]{2,}(?:-[a-z]{2,})*\b', re.I)
COMPOUND_FLOOR = 4

PROOF = re.compile(
    # Digits, thousands separators and a decimal point, but never a trailing
    # full stop. Absorbing it let "Don't Make Me Think, 2000. The reader…" read
    # as a proof claim, because the year swallowed the sentence break and then
    # reached across it for a noun. A number and its noun live in one sentence.
    r"([\d][\d,]*(?:\.\d+)?)\s*\+?\s*"
    r"((?:happy|early|active|satisfied|verified|trusted|delighted)\s+)?"
    r"(?:\w+\s+){0,1}"
    r"(users?|customers?|learners?|students?|teams?|members?|companies|businesses"
    r"|homeowners?|subscribers?|clients?|patients?|readers?|sites?|projects?)"
    # Closed with a word boundary, like `_root_pattern`. Without it `sites?`
    # matched inside "sitemaps", `teams?` inside "teamsters" and `projects?`
    # inside "projectors", and "12 sitemaps" scored as invented social proof.
    r"(?!\w)",
    re.I)


MAX_SCORE = 6


def audit(text, locate=None, boundaries=()):
    hits = {'vocab': [], 'phrases': [], 'punctuation': [], 'rhythm': [], 'proof': []}
    def count_pattern(group, label, pattern):
        matches = list(re.finditer(pattern, text, re.I))
        if matches:
            hits[group].append((label, len(matches)))
            if locate:
                for m in matches:
                    locate(m.start(), label)

    for word in VOCAB:
        count_pattern('vocab', word, _root_pattern(word))
    for word in VOCAB_EXACT:
        count_pattern('vocab', word, rf"(?<!\w){re.escape(word)}(?!\w)")
    for pattern, label in PHRASES:
        count_pattern('phrases', label, pattern)

    # Em-dash density: two or more in one sentence reads as machine cadence.
    # Bounded to a 220-char window on purpose — UI strings (nav items, quiz options,
    # labels) carry no terminal punctuation, so a naive sentence split merges the
    # whole page into one "sentence" and this rule fires on every page. Ask me how
    # I know. A linter that cries wolf gets switched off.
    start = 0
    for sentence in re.split(r'(?<=[.!?])(\s+)', text):
        dash_reported = compounds_reported = False
        for offset in range(0, len(sentence), 220):
            window = sentence[offset:offset + 220]
            if not dash_reported and window.count('—') >= 2:
                label = 'two or more em-dashes in one sentence'
                hits['punctuation'].append((label, window[:70].strip()))
                if locate:
                    locate(start + offset + window.index('—'), label)
                dash_reported = True
            compounds = list(COMPOUND.finditer(window))
            if not compounds_reported and len(compounds) >= COMPOUND_FLOOR:
                label = f'{len(compounds)} hyphenated compounds stacked in one sentence'
                hits['punctuation'].append((label, ', '.join(m[0] for m in compounds[:4])))
                if locate:
                    locate(start + offset + compounds[0].start(), label)
                compounds_reported = True
        start += len(sentence)

    # Floor of 3: two semicolons in a long technical page is a style, not a tell.
    if text.count(';') > max(3, len(text) // 1200):
        if locate:
            for m in re.finditer(';', text):
                locate(m.start(), 'semicolon-heavy for web copy')
        hits['punctuation'].append(('semicolon-heavy for web copy', f"{text.count(';')} found"))

    # Tricolon: the rule-of-three reflex. Two shapes, deliberately narrow.
    #
    # With the Oxford comma, three single words: "faster, smarter, and better".
    # Without it, the third item must be a 2–3 word phrase that ends the clause:
    # "Trusted, reliable and built to last". That phrase requirement is what
    # separates a rhetorical flourish from a plain list of services —
    # "Inspection, repair and replacement for homes and commercial buildings"
    # is three real things a roofer does, its third item runs long, and
    # flagging it would be exactly the wolf-crying that gets a linter switched
    # off. Note the shape is what is judged, not the meaning: a three-word
    # closing item ("replacement for homes") does fire, by design.
    for pat in (r'\b(\w{4,}),\s+(\w{4,}),\s+and\s+(\w{4,})\b',
                r'\b(\w{4,}),\s+(\w{4,})\s+and\s+((?:\w+\s+){1,2}\w+)\s*[.!?,;:]'):
        for m in re.finditer(pat, text):
            if locate:
                locate(m.start(), 'rule-of-three list')
            hits['rhythm'].append(('rule-of-three list', m.group(0)[:60]))

    for m in PROOF.finditer(text):
        if locate:
            locate(m.start(), 'possible invented proof')
        hits['proof'].append(m.group(0).strip())

    hits['pairing'], hits['echo'] = clause_pairing(text, locate, boundaries)
    return hits


def report(hits, label='', allow_proof=False):
    weights = {'vocab': 1, 'phrases': 1, 'punctuation': 1, 'rhythm': 1, 'proof': 1,
               'pairing': 1, 'echo': 0}
    if allow_proof:
        # The one rule a regex cannot judge: it sees a number beside a noun, not
        # whether you can evidence it. --allow-proof still prints the hits, but
        # stops a true, defensible claim from blocking a green build forever.
        weights['proof'] = 0
    failed = [k for k, v in hits.items() if v]
    score = MAX_SCORE - sum(weights[k] for k in failed)
    score = max(0, score)

    titles = {
        'vocab': 'AI vocabulary',
        'phrases': 'AI constructions',
        'punctuation': 'punctuation cadence',
        'rhythm': 'rule-of-three rhythm',
        'proof': 'possible invented proof',
        'pairing': 'aphoristic clause-pairing',
        'echo': 'clause echo and flat splice (advisory)',
    }

    if label:
        print(f'── {label}')
    for k in ('proof', 'phrases', 'vocab', 'punctuation', 'rhythm', 'pairing', 'echo'):
        if not hits[k]:
            continue
        print(f'  {titles[k]}:')
        for item in hits[k][:8]:
            print(f'    · {item[0] if isinstance(item, tuple) else item}'
                  + (f'  ({item[1]})' if isinstance(item, tuple) and len(item) > 1 else ''))
        if len(hits[k]) > 8:
            print(f'    · …and {len(hits[k]) - 8} more')

    print(f'\n  score {score}/{MAX_SCORE}', end='  ')
    print('CLEAN' if score == MAX_SCORE else 'needs a cleanse')
    return score


def main():
    commands = {'align': align_cli, 'compare': compare_cli, 'export': export_cli,
                'reader': reader_cli, 'seo': seo_cli, 'speech': speech_cli,
                'transcribe': transcribe_cli, 'rehearsal': rehearsal_cli, 'captions': captions_cli}
    if len(sys.argv) > 1 and sys.argv[1] in commands:
        return commands[sys.argv[1]](sys.argv[2:])
    parser = argparse.ArgumentParser(description="Score English copy on six editing rules.",
                                     epilog=f"Other commands: {', '.join(sorted(commands))}. Use COMMAND --help for arguments.")
    parser.add_argument('--version', action='version', version=f'SlopMonster {__version__}')
    parser.add_argument('input', nargs='*', metavar='INPUT', help='UTF-8 file, - for plain stdin, or words with --text')
    parser.add_argument('--text', action='store_true', help='score the input as literal text')
    parser.add_argument('--markdown', action='store_true', help='extract Markdown prose (automatic for .md files)')
    parser.add_argument('--view', metavar='ID', help='score one HTML element by ID')
    parser.add_argument('--allow-proof', action='store_true', help='report number claims without deducting a point')
    parser.add_argument('--lines', action='store_true', help='show the source lines containing findings')
    args = parser.parse_intermixed_args()
    if not args.input or (not args.text and len(args.input) != 1):
        parser.error('supply one file, - for stdin, or --text followed by copy')

    path = args.input[0]
    suffix = Path(path).suffix.lower() if not args.text else ''
    markdown = args.markdown or suffix == '.md'
    plain = args.text or path == '-' or suffix == '.txt'
    if args.view is not None and (plain or markdown):
        parser.error('--view requires an HTML file')
    html_blocks = set()
    boundaries = []
    try:
        if args.text:
            source = ' '.join(args.input)
        elif path == '-':
            source = sys.stdin.buffer.read().decode('utf-8')
        else:
            source = Path(path).read_text(encoding='utf-8')
        if markdown or plain:
            body = markdown_body(markdown_content(source)) if markdown else source
            chunks = [(body, 1)]
        else:
            page = parse_page(source, args.view)
            html_blocks = page.block_starts
            chunks = list(zip(page.parts, page.locations))
        text, line_at = located_text(chunks, boundaries, html_blocks, paragraphs=plain or markdown)
    except OSError as error:
        parser.exit(2, f'deslop: cannot read {path}: {error.strerror}\n')
    except ValueError as error:
        parser.exit(2, f'deslop: {error}\n')
    if not text:
        parser.exit(2, 'deslop: no visible copy to score — empty input\n')

    print(f'{len(text.split())} words of visible copy\n')
    findings = {}
    def locate(pos, label):
        findings.setdefault(line_at(pos), set()).add(label)

    hits = audit(text, locate if args.lines else None, boundaries)
    if findings:
        label = '<text>' if args.text else ('<stdin>' if path == '-' else path)
        lines = source.splitlines()
        for number in sorted(findings):
            print(f"{label}:{number} [{', '.join(sorted(findings[number]))}] {lines[number - 1].strip()}")
    return 0 if report(hits, allow_proof=args.allow_proof) == MAX_SCORE else 1


if __name__ == '__main__':
    sys.stdout.reconfigure(errors='replace')
    sys.exit(main())
