"""Advisory read-aloud checks for short English voiceover scripts."""
import argparse
import re

from pathlib import Path
import sys


WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")
SENTENCES = re.compile(r'(?<=[.!?])\s+')
VERBS = set("""am are is was were be been being has have had do does did can could may
might shall should must will would changes change work works worked tried took takes
take draft drafts get gets send sends show shows go goes went need needs want wants
see sees make makes made know knows pay paid say says call calls use uses cut cuts
ship ships run runs write writes read reads start starts stop stops buy bought ran rose flew left came sat kept hit put slept fell stand stood hear heard speaks spoke help helps
click open close press tap look keep meet build put try join turn watch book save""".split())
DETERMINER = r"(?:a|an|the|my|our|your|their|his|her|its|this|that|these|those)"
NAMED = re.compile(rf"\b{DETERMINER}\s+([a-z]+)", re.I)
ADDRESS = re.compile(r"\b(?:you|your|yours|yourself|yourselves)\b", re.I)


def has_verb(words):
    return any(w in VERBS or w.endswith(('ed', "'s", "'re", "'ll", "n't")) for w in words)


def names_subject(text):
    return any(m[1].lower() not in VERBS | {'matters', 'one', 'thing'} for m in NAMED.finditer(text))


def poster_fragment(words):
    if not 1 <= len(words) <= 8:
        return False
    # In "the future of work", "work" is the object of a preposition.
    prepositions = {'of', 'for', 'with', 'without'}
    core = [w for i, w in enumerate(words) if i == 0 or words[i - 1] not in prepositions]
    if has_verb(core):
        return False
    noun_ending = ('tion', 'ment', 'ness', 'ity')
    if len(words) == 1:
        return words[0].endswith(noun_ending)
    phrase = (words[0] in {'the', 'a', 'an', 'your', 'our', 'no', 'more', 'less'}
              or words[1] in prepositions or words[-1].endswith(noun_ending))
    return phrase and not any(w.endswith(('ing', 's')) for w in core[2:])


def speech_cli(argv):
    parser = argparse.ArgumentParser(description='Review an English voiceover script. Findings are advisory.')
    parser.add_argument('script', help='UTF-8 plain text, or - for stdin')
    args = parser.parse_args(argv)
    try:
        text = sys.stdin.buffer.read().decode('utf-8') if args.script == '-' else Path(args.script).read_text(encoding='utf-8')
    except (OSError, ValueError) as error:
        parser.exit(2, f'speech: {error}\n')
    if not WORD.search(text):
        parser.exit(2, 'speech: supply an English script with visible words\n')

    previous = ''
    seen_line = False
    count = 0

    def flag(label, tip):
        nonlocal count
        count += 1
        print(f'{args.script}:{number} [{label}] {line}\n  {tip}')

    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            previous = ''
            continue
        sentences = SENTENCES.split(line)
        words = WORD.findall(line.lower().replace('’', "'"))
        if len(sentences) >= 3 and sum(len(WORD.findall(s)) <= 2 for s in sentences) >= 2:
            flag('stacked fragments', 'Read the sequence aloud. Do the short beats help the listener?')
        if len(sentences) == 1:
            clauses = line.split(',')
            if len(clauses) == 2:
                left, right = (WORD.findall(c.lower()) for c in clauses)
                if (min(len(left), len(right)) >= 3 and has_verb(left) and has_verb(right)
                        and not re.match(r'\s*(?:and|but|or|so|yet|when|while|because|if|although)\b', clauses[1], re.I)
                        and not re.match(r'(?:when|while|because|if|although|after|before|unless)\b', line, re.I)):
                    flag('comma splice', 'Try a pause or say how the two thoughts connect.')
            # Restrict noun-phrase guesses to short slogan-shaped lines.
            if not line.endswith('?') and poster_fragment(words):
                flag('poster fragment', 'Can you hear an action here, or is this a deliberate headline?')
        if (seen_line and re.match(r'^(?:it|this|that)\s', line, re.I)
                and not names_subject(previous) and not names_subject(line)
                and len(words) > 1 and (has_verb(words[1:2]) or words[1].endswith('s'))):
            flag('unclear reference', 'What does the opening word refer to? Try naming it once.')
        previous = sentences[-1]
        seen_line = True
    if not ADDRESS.search(text):
        count += 1
        print('[audience address] The script never addresses the listener directly. Does the narration need to?')
    print(f'{count} speech advisories')
    return 0


if __name__ == '__main__':
    sys.exit(speech_cli(sys.argv[1:]))
