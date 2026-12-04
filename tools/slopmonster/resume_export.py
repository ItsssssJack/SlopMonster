"""Inspect the text recoverable from a PDF or DOCX résumé."""
import argparse
from pathlib import Path
import posixpath
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile


def local(name):
    return name.rsplit('}', 1)[-1]


def attr(node, key):
    return next((v for k, v in node.attrib.items() if local(k) == key), '')


def docx_text(path):
    warnings = []
    lines = []

    def walk(node):
        tag = local(node.tag)
        if tag in {'del', 'moveFrom', 'instrText', 'delText', 'Fallback'}:
            return
        if tag == 'r' and any(local(e.tag) in {'vanish', 'webHidden'} and attr(e, 'val') not in {'false', '0', 'off'}
                              for props in node if local(props.tag) == 'rPr' for e in props):
            return
        if tag == 'tr' and sum(local(c.tag) == 'tc' for c in node) > 1:
            warnings.append('multi-cell table: check that row-by-row reading keeps each item together')
        if tag == 'cols' and (attr(node, 'num') not in {'', '0', '1'} or len(node) > 1):
            warnings.append('column layout: inspect the extracted reading order')
        if tag == 'txbxContent':
            warnings.append('floating text box: inspect its position in the extracted text')
        if tag == 't':
            lines.append(node.text or '')
        elif tag == 'tab':
            lines.append('\t')
        elif tag in {'br', 'cr'}:
            lines.append('\n')
        else:
            for child in node:
                walk(child)
            if tag == 'p':
                lines.append('\n')

    def xml(archive, part):
        if archive.getinfo(part).file_size > 32 * 1024 * 1024:
            raise ValueError(f'DOCX text part too large: {part}')
        return ET.fromstring(archive.read(part))

    try:
        with ZipFile(path) as archive:
            root = xml(archive, 'word/document.xml')
            refs = [(local(n.tag), attr(n, 'id')) for n in root.iter()
                    if local(n.tag) in {'headerReference', 'footerReference'}]
            parts = {}
            if refs:
                relationships = xml(archive, 'word/_rels/document.xml.rels')
                parts = {r.get('Id'): posixpath.normpath(posixpath.join('word', r.get('Target', ''))).lstrip('/')
                         for r in relationships if r.get('TargetMode') != 'External'}
            for kind in ('headerReference', 'body', 'footerReference'):
                if kind == 'body':
                    walk(root)
                else:
                    for part in dict.fromkeys(parts[rid] for tag, rid in refs if tag == kind):
                        walk(xml(archive, part))
    except (BadZipFile, KeyError, ET.ParseError, RuntimeError) as error:
        raise ValueError(f'unreadable DOCX: {error}') from error
    return ''.join(lines), list(dict.fromkeys(warnings))


def pdf_text(path):
    binary = shutil.which('pdftotext')
    if not binary:
        raise ValueError('PDF extraction requires Poppler pdftotext on PATH')

    def convert(options):
        command = [binary, *options, '-enc', 'UTF-8', str(path.resolve()), '-']
        try:
            result = subprocess.run(command, capture_output=True, timeout=30)
        except subprocess.TimeoutExpired as error:
            raise ValueError('PDF extraction timed out') from error
        if result.returncode:
            raise ValueError(result.stderr.decode(errors='replace').strip() or 'PDF extraction failed')
        return result.stdout.decode('utf-8')

    text = convert([])
    warnings = []
    pages = text.split('\f')
    if pages and not pages[-1].strip():
        pages.pop()
    for n, page in enumerate(pages, 1):
        if not page.strip():
            warnings.append(f'page {n}: no extractable text; inspect for scanned content')
    layout = convert(['-layout'])
    for n, page in enumerate(layout.split('\f'), 1):
        right_edges = set()
        for line in page.splitlines():
            starts = {m.end() for m in re.finditer(r'(?<=\S)[ \t]{2,}(?=\S)', line)}
            if starts & right_edges:
                break
            right_edges.update(starts)
        else:
            continue
        warnings.append(f'page {n}: repeated horizontal gaps suggest columns; inspect reading order')
    return text, warnings


def extract(path):
    suffix = path.suffix.lower()
    if suffix == '.docx':
        text, warnings = docx_text(path)
    elif suffix == '.pdf':
        text, warnings = pdf_text(path)
    else:
        raise ValueError('expected a PDF or DOCX file')
    if not text.strip():
        warnings.append('no readable text recovered')
    return text, warnings


SECTION = re.compile(r'(?:professional summary|summary|profile|(?:professional |work |relevant )?experience|'
                     r'employment(?: history)?|work history|education|(?:technical )?skills|projects|certifications|'
                     r'publications|languages|volunteering|awards)', re.I)
EMAIL = re.compile(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}')
PHONE = re.compile(r'(?<![\w+])\+?\(?\d[\d() .\-\u00a0]{5,}\d(?!\w)')
URL = re.compile(r'https?://[^\s<>()\]]+', re.I)


def flat(text):
    return ' '.join(text.casefold().split())


def headings(text):
    for line in text.splitlines():
        stripped = line.strip(' \t#*:').strip()
        if SECTION.fullmatch(stripped):
            yield stripped


def reference_checks(text, source, expected):
    clean = flat(text)
    warnings = []
    previous = -1
    for anchor in expected:
        where = clean.find(flat(anchor), previous + 1)
        if where < 0:
            issue = 'out of expected order' if flat(anchor) in clean else 'missing expected text'
            warnings.append(f'{issue}: {anchor}')
        else:
            previous = where
    if source is not None:
        actual = [flat(h) for h in headings(text)]
        previous = -1
        for heading in dict.fromkeys(headings(source)):
            if flat(heading) not in actual:
                warnings.append(f'source heading missing as a separate line: {heading}')
                continue
            index = actual.index(flat(heading))
            if index < previous:
                warnings.append(f'source heading out of order: {heading}')
            previous = max(previous, index)
        exported_emails = {e.casefold() for e in EMAIL.findall(text)}
        for email in dict.fromkeys(EMAIL.findall(source)):
            if email.casefold() not in exported_emails:
                warnings.append(f'source email missing: {email}')
        def phones(passage):
            for phone in PHONE.findall(passage):
                digits = re.sub(r'\D', '', phone)
                if 9 <= len(digits) <= 15 or re.fullmatch(r'\d{3}-\d{4}', phone):
                    yield digits, phone

        exported_numbers = dict(phones(text))
        for digits, phone in dict(phones(source)).items():
            if digits not in exported_numbers:
                warnings.append(f'source phone missing: {phone}')
        exported_urls = {url.rstrip('.,;') for url in URL.findall(text)}
        for url in dict.fromkeys(URL.findall(source)):
            url = url.rstrip('.,;')
            if url not in exported_urls:
                warnings.append(f'source URL missing from visible text: {url}')
    return warnings


def export_cli(argv):
    parser = argparse.ArgumentParser(prog='deslop.py export', description='Inspect text and reading order in a résumé export.')
    parser.add_argument('file', type=Path, help='PDF or DOCX résumé')
    parser.add_argument('--source', type=Path, help='UTF-8 text or Markdown source for heading and contact checks')
    parser.add_argument('--expect', action='append', default=[], metavar='TEXT', help='expected visible text, repeated in reading order')
    args = parser.parse_args(argv)
    if any(not phrase.strip() for phrase in args.expect):
        parser.error('expected text cannot be blank')
    try:
        text, warnings = extract(args.file)
        source = args.source.read_text(encoding='utf-8') if args.source else None
        if source is not None and not source.strip():
            raise ValueError('source is empty')
        warnings += reference_checks(text, source, args.expect)
    except (ValueError, OSError) as error:
        parser.exit(2, f'export: {error}\n')
    sys.stdout.write(text)
    for warning in warnings:
        print(f'export: review: {warning}', file=sys.stderr)
    return int(bool(warnings))
