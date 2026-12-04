"""Public CLI checks for reader isolation, export evidence and directional claim changes."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


CLI = Path(__file__).resolve().parents[1] / 'tools' / 'deslop.py'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def docx_fixture(path):
    def p(value):
        return f'<w:p><w:r><w:t>{value}</w:t></w:r></w:p>'

    with ZipFile(path, 'w') as archive:
        archive.writestr('[Content_Types].xml', '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                         '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                         '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/></Types>')
        relationships = 'http://schemas.openxmlformats.org/package/2006/relationships'
        archive.writestr('_rels/.rels', f'<Relationships xmlns="{relationships}"><Relationship Id="doc" Type="{R}/officeDocument" Target="word/document.xml"/></Relationships>')
        archive.writestr('word/_rels/document.xml.rels', f'<Relationships xmlns="{relationships}"><Relationship Id="h" Type="{R}/header" Target="header1.xml"/></Relationships>')
        archive.writestr('word/header1.xml', f'<w:hdr xmlns:w="{W}">{p("ada@example.org")}</w:hdr>')
        archive.writestr('word/document.xml', f'<w:document xmlns:w="{W}" xmlns:r="{R}"><w:body>'
                         + p('Experience') + p('I led the billing migration.')
                         + '<w:tbl><w:tr><w:tc>' + p('Skills') + '</w:tc><w:tc>' + p('SQL')
                         + '</w:tc></w:tr></w:tbl><w:sectPr><w:headerReference w:type="default" r:id="h"/>'
                         + '</w:sectPr></w:body></w:document>')


def pdf_fixture(path, *, blank=False, single_column=False):
    # A one-page PDF with an actual cross-reference table and positioned text.
    stream = '' if blank else ('BT /F1 12 Tf 50 740 Td (Experience) Tj 300 0 Td (Skills) Tj '
                               '-300 -20 Td (Led the migration.) Tj 300 0 Td (SQL) Tj ET')
    if single_column:
        stream = 'BT /F1 12 Tf 50 740 Td (Experience) Tj 0 -18 Td (I led the billing migration.) Tj ET'
    objects = ['<< /Type /Catalog /Pages 2 0 R >>', '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
               '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
               '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
               f'<< /Length {len(stream)} >>\nstream\n{stream}\nendstream']
    data = bytearray(b'%PDF-1.4\n')
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f'{i} 0 obj\n{obj}\nendobj\n'.encode())
    xref = len(data)
    data.extend(b'xref\n0 6\n0000000000 65535 f \n')
    for offset in offsets:
        data.extend(f'{offset:010d} 00000 n \n'.encode())
    data.extend(f'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode())
    path.write_bytes(data)


def cli(*args, stdin='', env=None):
    return subprocess.run([sys.executable, CLI, *args], input=stdin, env=env, text=True, capture_output=True)


class ReviewTests(unittest.TestCase):
    def test_docx_reference(self):
        with tempfile.TemporaryDirectory() as work:
            resume = Path(work) / 'cv.docx'
            source = Path(work) / 'original.md'
            source.write_text('# Education\n# Skills\n# Experience\nada@example.org\n+1 (212) 555-0198\n', encoding='utf-8')
            docx_fixture(resume)
            r = cli('export', resume, '--source', source, '--expect', 'SQL', '--expect', 'migration')
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertEqual(r.stdout.splitlines(), ['ada@example.org', 'Experience', 'I led the billing migration.', 'Skills', 'SQL'])
            for item in ('multi-cell table', 'missing as a separate line: Education', 'source heading out of order: Experience',
                         'out of expected order: migration', 'phone missing'):
                self.assertIn(item, r.stderr)
            self.assertNotIn('email missing', r.stderr)
            resume.write_text('broken')
            self.assertEqual(cli('export', resume).returncode, 2)

    @unittest.skipUnless(shutil.which('pdftotext'), 'PDF checks require Poppler')
    def test_pdf_reading_order(self):
        with tempfile.TemporaryDirectory() as work:
            resume = Path(work) / 'cv.pdf'
            pdf_fixture(resume)
            r = cli('export', resume, '--expect', 'Experience')
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertIn('Led the migration.', r.stdout)
            self.assertIn('columns', r.stderr)
            pdf_fixture(resume, single_column=True)
            r = cli('export', resume, '--expect', 'Experience', '--expect', 'billing migration')
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertFalse(r.stderr)
            pdf_fixture(resume, blank=True)
            r = cli('export', resume)
            self.assertEqual(r.returncode, 1)
            self.assertIn('no readable text', r.stderr)

    def test_pdf_dependency_error(self):
        r = cli('export', 'example.pdf', env=dict(os.environ, PATH=''))
        self.assertEqual(r.returncode, 2)
        self.assertIn('pdftotext', r.stderr)

    def test_claim_changes_are_directional(self):
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / 'old'
            old = 'Our team assisted with the migration prototype.'
            new = 'I led the production migration.'
            source.write_text(old)
            result = cli('compare', source, '-', stdin=new)
            for label in ('ownership', 'delivery stage', 'attribution'):
                self.assertIn(f'possible claim inflation ({label})', result.stdout)
            self.assertEqual(result.returncode, 1)
            source.write_text(new)
            self.assertEqual(cli('compare', source, '-', stdin=old).returncode, 0)
            self.assertEqual(cli('compare', source, '-', stdin=new.replace('migration', 'deployment')).returncode, 0)

    def test_reader_freezes_answers_and_checks_quotes(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            brief = root / 'secret-brief.txt'
            brief.write_text('By Monday. BRIEF_ONLY')
            binary = root / 'codex'
            binary.write_text("""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
a=sys.argv
assert '--ephemeral' in a and '--ignore-user-config' in a and Path.cwd() != Path(os.environ['LOG'])
prompt=sys.stdin.read()
with (Path(os.environ['LOG'])/'calls').open('a') as f: f.write(json.dumps(prompt)+'\\n')
rows={}
for key,quote in [('actor','Ada'),('action','send the invoice'),('deadline','Friday')]:
    row={'status':'answered','answer':quote,'quote':quote}
    if 'reader_answers' in prompt:
        row={'status':'conflict','answer':'Different day','quote':'Monday'} if key=='deadline' else {'status':'unspecified','answer':'No expectation','quote':''}
    elif os.environ.get('BAD'): row['quote']='Invented quotation'
    rows[key]=row
Path(a[a.index('--output-last-message')+1]).write_text(json.dumps(rows))
""")
            binary.chmod(0o755)
            env = dict(os.environ, PATH=f'{root}:{os.environ["PATH"]}', LOG=work)
            r = cli('reader', 'email', '-', '--brief', brief, stdin='Ada, send the invoice by Friday.', env=env)
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertIn('[conflict]', r.stdout)
            first, second = [json.loads(v) for v in (root / 'calls').read_text().splitlines()]
            self.assertNotIn('BRIEF_ONLY', first)
            self.assertNotIn(str(brief), first)
            self.assertIn('BRIEF_ONLY', second)
            self.assertIn('reader_answers', second)
            self.assertNotIn('Ada, send the invoice by Friday.', second)
            r = cli('reader', 'email', '-', stdin='Ada, send the invoice by Friday.', env=dict(env, BAD='1'))
            self.assertEqual(r.returncode, 2)
            self.assertIn('quote missing', r.stderr)


if __name__ == '__main__':
    unittest.main()
