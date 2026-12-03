"""Public CLI regression cases for source locations, fidelity checks and SEO metrics."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / 'tools' / 'deslop.py'


def run(*args, stdin=''):
    return subprocess.run([sys.executable, CLI, *args], input=stdin, text=True, capture_output=True)


class EditorialTests(unittest.TestCase):
    def test_scoped_seo_counts(self):
        html = """<html><head><title>Roof repair</title>
        <meta name="description" content="roof repair"></head><body>
        <h1>Roof <em>repair</em></h1><p>Book roof repair today.</p>
        <h2>Call us</h2><p hidden>Roof repair</p><script>roof repair</script></body></html>"""
        result = run('seo', '-', '--format', 'html', '--keyword', 'roof repair', '--keyword', 'roo', stdin=html)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('8 body words', result.stdout)
        self.assertIn('2 body matches; 25.00 per 100 words; 50.00% word coverage', result.stdout)
        for field in ('title', 'description', 'H1'):
            self.assertIn(f'{field}: present', result.stdout)
        self.assertIn('H2: absent', result.stdout)
        self.assertIn('roo: 0 body matches', result.stdout)

    def test_markdown_and_plain_seo(self):
        md = '---\ntitle: Roof repair\n---\n# Roof repair\n\n`roof repair`\n\n~~~\nroof repair\n~~~\n## Call today'
        result = run('seo', '-', '--format', 'markdown', '--keyword', 'roof repair', stdin=md)
        for expected in ('4 body words', '1 body matches', 'H1: present', 'H2: absent'):
            self.assertIn(expected, result.stdout)
        plain = run('seo', '-', '--keyword', 'roof repair', stdin='roof\n\nrepair')
        self.assertIn('0 body matches', plain.stdout)
        self.assertNotIn('H1:', plain.stdout)
        html = '<p>roof</p><p>repair</p>'
        self.assertIn('0 body matches', run('seo', '-', '--format', 'html', '--keyword', 'roof repair', stdin=html).stdout)
        self.assertEqual(run('seo', '-', stdin='Call today.').returncode, 0)
        self.assertEqual(run('seo', '-', '--keyword', '!', stdin='Call today.').returncode, 2)
        self.assertEqual(run('seo', '-', stdin=' ').returncode, 2)

    def test_line_locations_keep_global_score(self):
        md = '~~~\nseamless\n~~~\nFine.\nWhether you’re a roofer\nor a painter, call us.\nUnlock it.'
        r = run('--lines', '--markdown', '-', stdin=md)
        self.assertEqual(r.returncode, 1)
        self.assertIn('<stdin>:5', r.stdout)
        self.assertIn('<stdin>:7', r.stdout)
        self.assertNotIn('<stdin>:2', r.stdout)
        self.assertEqual(r.stdout.split('score ')[-1], run('--markdown', '-', stdin=md).stdout.split('score ')[-1])
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / 'page.html'
            path.write_text('<p hidden>Unlock.</p>\n<section id="s">Call&#10;us. Un<b>lock</b>.</section>', encoding='utf-8')
            r = run('--lines', path, '--view', 's')
            self.assertIn(f'{path}:2 [unlock]', r.stdout)
            self.assertNotIn(f'{path}:1', r.stdout)
        lines = run('--lines', '-', stdin='Wait;\nWait;\nWait;\nWait;')
        self.assertIn('<stdin>:4 [semicolon-heavy', lines.stdout)

    def test_brief_alignment(self):
        with tempfile.TemporaryDirectory() as work:
            brief = Path(work) / 'posting.md'
            brief.write_text('The role requires PostgreSQL, C++ and incident response.', encoding='utf-8')
            resume = 'I migrated the billing database to `PostgreSQL`. I also used C.'
            result = run('align', brief, '-', '--keyword', 'PostgreSQL', '--keyword', 'incident response',
                         '--keyword', 'C++', stdin=resume)
            self.assertEqual(result.returncode, 0)
            self.assertIn('draft: I migrated the billing database to `PostgreSQL`.', result.stdout)
            self.assertEqual(result.stdout.count('draft: no exact match'), 2)
            doc = Path(work) / 'resume.md'
            doc.write_text(resume, encoding='utf-8')
            self.assertIn('draft: I migrated the billing database to PostgreSQL.',
                          run('align', brief, doc, '--keyword', 'PostgreSQL').stdout)
            for request, draft, term in [('Confirm the renewal date.', 'Your renewal date is 5 May.', 'renewal date'),
                                         ('How do I fix a roof leak?', 'Find the roof leak before you start.', 'roof leak')]:
                brief.write_text(request, encoding='utf-8')
                report = run('align', brief, '-', '--keyword', term, stdin=draft)
                self.assertIn('draft: ' + draft, report.stdout)
                self.assertIn('brief: ' + request, report.stdout)
            self.assertEqual(run('align', '-', '-', '--keyword', 'SQL').returncode, 2)
            self.assertEqual(run('align', brief, '-', stdin=resume).returncode, 2)

    def test_compare_tracks_changes_and_keeps_context(self):
        old = 'Please send [form](/a) by 4 pm Friday. We may wait.\nKeep "{{user}}" here.'
        new = 'Send [form](/b) by 5 pm Thursday. We will wait.\nKeep "{{name}}" here.'
        with tempfile.TemporaryDirectory() as work:
            a = Path(work) / 'before.md'
            a.write_text(old, encoding='utf-8')
            r = run('compare', a, '-', stdin=new)
            self.assertEqual(r.returncode, 1, r.stderr)
            for detail in ('4 pm → 5 pm', 'friday → thursday', 'may → will', '/a → /b',
                           '{{user}} → {{name}}', 'quoted words:', f'{a}:1', '+ -:2'):
                self.assertIn(detail, r.stdout)
            self.assertEqual(run('compare', a, '-', stdin=old.replace('Please send', 'Send')).returncode, 0)
            self.assertEqual(run('compare', a, '-', stdin='').returncode, 2)
            self.assertEqual(run('compare', '-', '-', stdin=new).returncode, 2)


if __name__ == '__main__':
    unittest.main()
