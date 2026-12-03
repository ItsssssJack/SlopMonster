"""Extract searchable copy and map it to the original document."""
from bisect import bisect_right
from html import unescape
from html.parser import HTMLParser
import re


def normalise(t):
    """Fold the typographic variants back to the plain ones the rules match.

    A non-breaking hyphen is not `-`, \xa0 is not a space, and a curly
    apostrophe is not `'`. Miss any of them and `cutting-edge`,
    `it's not just X` and `whether you're` all stop matching on real copy,
    because real copy is exactly where the pretty characters come from.

    Every input path runs through here. Markdown skipped it once, and the
    construction rules went blind on every .md file with a smart quote in it.
    """
    t = t.replace('‑', '-').replace('\xa0', ' ').replace('’', "'")
    return re.sub(r'\s+', ' ', t).strip()


class PageCopy(HTMLParser):
    """Collect text from the first matching subtree, respecting hidden ancestors."""

    void = set("area base br col embed hr img input link meta param source track wbr".split())
    blocks = set(("address article aside blockquote br button caption dd details dialog div dl dt "
                  "fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 header hr li main nav "
                  "ol option p pre section summary table td th tr ul").split())

    def __init__(self, view):
        super().__init__(convert_charrefs=False)
        self.view = view
        self.found = view is None
        self.stack = []
        self.parts = []
        self.locations = []
        self.block_starts = set()

    def read(self, source):
        self.source_lines = source.split('\n')
        self.feed(source)
        self.close()

    def append(self, value):
        self.parts.append(value)
        self.locations.append(self.getpos()[0])

    def handle_starttag(self, tag, attrs):
        parent_visible = self.stack[-1][1] if self.stack else True
        selected = self.stack[-1][2] if self.stack else self.view is None
        attrs = dict(attrs)
        if not self.found and attrs.get('id') == self.view:
            selected = self.found = True
        visible = parent_visible and tag not in {'head', 'script', 'style', 'template'} and 'hidden' not in attrs
        if visible and selected and tag in self.blocks:
            self.block_starts.add(len(self.parts))
            self.append(' ')
        if tag not in self.void:
            self.stack.append((tag, visible, selected))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            name, visible, selected = self.stack[index]
            if name == tag:
                del self.stack[index:]
                if visible and selected and tag in self.blocks:
                    self.block_starts.add(len(self.parts))
                    self.append(' ')
                break

    def handle_entityref(self, name):
        # HTMLParser also calls this for a bare ampersand in "AT&T today".
        line, column = self.getpos()
        token = self.source_lines[line - 1][column:column + len(name) + 2]
        reference = '&' + name + (';' if token.endswith(';') else '')
        self.handle_data(unescape(reference))

    def handle_charref(self, name):
        self.handle_data(unescape(f"&#{name};"))

    def handle_data(self, data):
        if self.stack:
            _, visible, selected = self.stack[-1]
            if visible and selected:
                self.append(data)
        elif self.view is None:
            self.append(data)


def parse_page(html, view=None):
    parser = PageCopy(view)
    parser.read(html)
    if not parser.found:
        raise ValueError(f'no element with id "{view}"')
    return parser


def visible_text(html, view=None):
    return normalise(''.join(parse_page(html, view).parts))


def markdown_content(md, *, keep_inline_code=False):
    """The prose of a Markdown file, with the specimens removed.

    A literal is not copy. A README that documents `delve` has not shipped the
    word, it has quoted it, and a linter that cannot tell the difference makes
    every catalogue score zero. So four things come out before scoring:

      fenced blocks   ```…```      commands and code, never prose
      inline code     `delve`      the specimen being named
      struck text     ~~before~~   the line being shown as wrong, on purpose
      images          ![alt](src)  alt text is metadata, not body copy

    Link text stays, because that is read as part of the sentence. Everything
    else is scored exactly as before: this strips markup, it does not soften a
    single rule.
    """
    # A shorter fence inside a longer example is part of the example.
    prose = []
    fence = None
    for line in md.splitlines(keepends=True):
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
            prose.append('\n' if line.endswith('\n') else '')
        elif marker and (marker[1][0] == '~' or '`' not in marker[2]):
            fence = marker[1]
            prose.append(' . \n' if line.endswith('\n') else ' . ')
        else:
            prose.append(line)
    md = ''.join(prose)
    def boundary(match):
        return ' . ' + '\n' * match[0].count('\n')

    md = re.sub(r'!\[[^\]]*\]\([^)]*\)', boundary, md)
    md = re.sub(r'\[([^\]]*)\]\([^)]*\)', lambda m: m[1] + '\n' * (m[0].count('\n') - m[1].count('\n')), md)
    code = r'(?<!`)(`+)(?!`)(.*?)(?<!`)\1(?!`)'
    md = re.sub(code, r'\2' if keep_inline_code else boundary, md, flags=re.S)
    return re.sub(r'~~.*?~~', boundary, md, flags=re.S)


def markdown_body(md):
    md = re.sub(r'^ {0,3}#{1,6}[ \t]*(.*)$', r' . \1 . ', md, flags=re.M)
    md = md.replace('|', ' . ')
    md = re.sub(r'^[ \t]*(?:[-*+]|\d+\.)[ \t]+', ' . ', md, flags=re.M)
    md = re.sub(r'^[ \t]*>[ \t]?', ' . ', md, flags=re.M)
    md = re.sub(r'[*_>]', ' ', md)
    return md if re.search(r"\w", md) else ""


def markdown_prose(md):
    return normalise(markdown_body(markdown_content(md)))


def located_text(chunks, boundaries, html_blocks, *, paragraphs):
    """Collapse whitespace across HTML fragments while retaining source line positions."""
    pieces, offsets, lines = [], [], []
    length = 0
    pending_space = False
    for part, (value, first_line) in enumerate(chunks):
        if part in html_blocks:
            boundaries.append(length)
        for index, line in enumerate(value.splitlines(keepends=True)):
            if paragraphs and not line.strip():
                boundaries.append(length)
            for match in re.finditer(r'\s+|\S+', line):
                if match[0].isspace():
                    pending_space = True
                    continue
                if pending_space and length:
                    pieces.append(' ')
                    length += 1
                pending_space = False
                number = first_line + index
                if not lines or number != lines[-1]:
                    offsets.append(length)
                    lines.append(number)
                token = normalise(match[0])
                pieces.append(token)
                length += len(token)
    return ''.join(pieces), lambda pos: lines[bisect_right(offsets, pos) - 1]
