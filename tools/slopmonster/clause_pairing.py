"""Rule six, adapted from Ryan Bundy's upstream SlopMonster PR #14."""
from collections import Counter
import re

ABBREV = frozenset('e.g. i.e. etc. vs. cf. no. fig. ch. pp. mr. mrs. dr. st.'.split())
_WORD = re.compile(r"[A-Za-z][A-Za-z'-]*")

# Function words, too common to mean anything when two clauses share one.
PAIRING_STOP = frozenset("""
about above after again against almost along already also although always among another
because become becomes been before behind being below beside besides better between beyond
both bring cannot come could does doing done down during each either enough even ever
every everything except first from further getting given gives going gone have having
here hers himself his however inside instead into itself just keep kept like made make
makes making many maybe might more most much must myself near needs neither never next
nobody none nothing often once only other others ought ourselves outside over past
perhaps please quite rather really same seems several shall should simply since some
something sometimes soon still such taken takes than that their theirs them themselves
then there these they thing things this those though through thus together toward under
until upon used uses using very want well went were what when where whether which while
whole whose will with within without would your yours yourself
""".split())

# "Developers call this a linter. Everyone else can call it a checker that will
# not let you ship." Two adjacent sentences that each relabel the same thing for
# a different audience. The object must be third person, which is what keeps
# every "call us today" out of it.
CALL = re.compile(
    r"^(.+?)\s+(?:(?:can|could|would|will|may|might)\s+)?calls?\s+"
    r"(?:it|this|that|these|those|them)\s+"
    r"(?:(?:an?|the)\s+)?([a-z][a-z-]{2,})", re.I)

# The guard that keeps the function-invocation sense out: "The client calls it
# once at startup. The server calls it again on reconnect." is not a relabel.
CALL_ADVERB = frozenset("""
once twice again back later directly first last home out off now then early often
daily nightly twice repeatedly asynchronously synchronously internally externally
""".split())

COUNTS = 'one two three four five six seven eight nine ten'.split()
ORDINALS = 'first second third fourth fifth sixth seventh eighth ninth tenth'.split()
COUNT_OPEN = re.compile(r'^(' + '|'.join(COUNTS) + r'|[0-9]{1,2})\s+[a-z]', re.I)
ORDINAL_OPEN = re.compile(r'^the\s+(' + '|'.join(ORDINALS) + r')\s+([\w-]+)', re.I)

ORDINAL_VERB = frozenset("""
is was are were does do did has have had goes comes came asks adds matters counts sells
tells makes takes gets says can cannot will must should would could might shows means
answers explains checks catches runs reads writes holds stops starts ends belongs
""".split())

# "a page that smells of it is a page they stop trusting." The same head noun
# opens and closes the clause, so the sentence arrives back where it started
# instead of developing.
#
# Both determiners must be INDEFINITE, and that restriction is the rule. The
# definite form is a referential identity claim carrying real information —
# "The default branch in that repo is the branch the workflow checks out",
# "The first argument you pass is the argument the callback receives". Five of
# five ordinary technical sentences of that shape fire on the naive version.
# A linter that cries wolf gets switched off.
#
# The two-modifier tolerance is what sees "a sales failure before it is a
# writing failure", and it is only safe because of the indefinite restriction.
# The two decisions are coupled. Do not keep one without the other.
#
# "A backup that is not restored is not a backup" stays clean for free: the
# determiner must follow the copula immediately, and negation puts `not` there.
CHIASMUS = re.compile(
    r'\b(?:a|an)\s+(?:[a-z]+\s+){0,2}?([a-z]{4,})\b'
    r'[^.!?]{2,60}?'
    r'\b(?:is|was|are|were)\s+(?:a|an)\s+(?:[a-z]+\s+){0,2}?\1\b'
    r'[^.!?]{0,60}', re.I)

# A subordinator IS the logical connector whose absence defines a flat splice.
SPLICE_SUBORDINATOR = re.compile(
    r'\b(?:because|since|so|then|therefore|thus|which|when|while|if|unless|after|'
    r'before|although|though|whereas|until|once)\b', re.I)
SPLICE_SUBJECT = re.compile(r"^(?:a|an|the|it|this|that|they|we|you|i|he|she|there)\b|^[A-Z]")

ADVISORY_CAP = 5


def _words(s):
    return _WORD.findall(s)


def _content(s):
    """The words in a clause that could carry an echo. Everything else is glue."""
    return {w.lower() for w in _words(s)
            if len(w) >= 5 and w.lower() not in PAIRING_STOP}


def _relabel(sentence):
    match = CALL.match(sentence)
    if match:
        subject, label = (word.lower() for word in match.groups())
        if label not in CALL_ADVERB and not label.endswith('ly'):
            return subject, label
    return None


def _ordinal_drumbeat(first, second):
    count = COUNT_OPEN.match(first)
    ordinal = ORDINAL_OPEN.match(second)
    if not count or not ordinal or ordinal[2].lower() not in ORDINAL_VERB:
        return False
    # Picking a member of an existing set ("Three reports ... The first is ...")
    # conveys information. The reported flourish counts up to an extra member.
    token = count[1].lower()
    value = int(token) if token.isdigit() else COUNTS.index(token) + 1
    return ORDINALS.index(ordinal[1].lower()) == value


def _units(text, boundaries):
    """Yield (offset, sentence), with None between independent blocks of prose."""
    start = 0
    for end in (*boundaries, len(text)):
        segment = text[start:end]
        cursor = 0
        # A standalone dot is the Markdown extractor's structural separator.
        for match in re.finditer(r'(?<!\S)\.(?!\S)|(?<=[.!?])\s+', segment):
            raw = segment[cursor:match.start()]
            if raw.strip():
                yield start + cursor + len(raw) - len(raw.lstrip()), raw.strip()
            if match[0] == '.':
                yield None
            cursor = match.end()
        raw = segment[cursor:]
        if raw.strip():
            yield start + cursor + len(raw) - len(raw.lstrip()), raw.strip()
        start = end
        yield None


def clause_pairing(text, locate=None, boundaries=()):
    """Return scored and advisory (label, excerpt) findings in reading order."""
    scored, advisory = [], []
    units = list(_units(text, boundaries))
    frequency = Counter(word for unit in units if unit for word in _content(unit[1]))

    def record(group, label, excerpt, offset):
        if group is advisory and len(group) >= ADVISORY_CAP:
            return
        group.append((label, excerpt))
        if locate:
            locate(offset, label if group is scored else label + ' (advisory)')

    previous = None
    for unit in units:
        if unit is None:
            previous = None
            continue
        offset, sentence = unit
        words = _words(sentence)
        if previous:
            prev_offset, first, first_words = previous
            excerpt = f'{first[:38]} … {sentence[:38]}'
            if len(first_words) <= 14 and len(words) <= 14:
                left, right = _relabel(first), _relabel(sentence)
                if left and right and left[0] != right[0] and left[1] != right[1]:
                    record(scored, 'relabel-pairing', excerpt, prev_offset)
            if len(first_words) <= 14 and len(words) <= 16 and _ordinal_drumbeat(first, sentence):
                record(scored, 'ordinal-drumbeat', excerpt, prev_offset)
            if 3 <= len(first_words) <= 12 and 3 <= len(words) <= 12:
                shared = sorted(w for w in _content(first) & _content(sentence) if frequency[w] <= 3)
                if shared:
                    record(advisory, f'echo-pairing on "{shared[0]}"', excerpt, prev_offset)

        match = CHIASMUS.search(sentence)
        if match:
            record(scored, f'noun-chiasmus on "{match[1].lower()}"',
                   match[0][:70].strip(), offset + match.start())

        halves = re.split(r',\s+and\s+', sentence, flags=re.I)
        if len(halves) == 2:
            left, right = halves
            if (',' not in left and ',' not in right
                    and 5 <= len(_words(left)) <= 14 and 5 <= len(_words(right)) <= 14
                    and SPLICE_SUBJECT.match(right) and not SPLICE_SUBORDINATOR.search(right)
                    and not (_content(left) & _content(right))):
                record(advisory, 'flat-splice', sentence[:70], offset)

        tail = sentence.rsplit(None, 1)[-1].lower()
        previous = None if tail in ABBREV else (offset, sentence, words)

    return scored, advisory
