"""Run the five spoken-script checks against positive and ordinary examples."""
from pathlib import Path
import subprocess
import sys
import unittest


def cli(*args, stdin):
    return subprocess.run([sys.executable, Path(__file__).with_name('despeak.py'), *args],
                          input=stdin, text=True, capture_output=True)


class SpeechTests(unittest.TestCase):
    def test_issue_examples_and_controls(self):
        for label, flagged, clean in (
            ('stacked fragments', 'Specs. Backlog. Tickets.', 'I tried it and it worked.'),
            ('comma splice', 'A task that took a day, AI drafts it in minutes.', 'On Tuesday, I finally shipped it.'),
            ('poster fragment', 'The future of work.', 'This changes how you work.'),
            ('unclear reference', 'We waited.\nThis changes everything.', 'I replaced the microphone.\nIt works now.'),
            ('audience address', 'I tried it yesterday.', 'Could you try it today?'),
        ):
            with self.subTest(label=label):
                hit = cli('-', stdin=flagged)
                self.assertEqual(hit.returncode, 0)
                self.assertIn(f'[{label}]', hit.stdout)
                self.assertNotIn(f'[{label}]', cli('-', stdin=clean).stdout)
        r = cli('-', stdin='We tried.\nIt changes everything.')
        self.assertIn('-:2 [unclear reference] It changes everything.', r.stdout)
        for phrase in ['Productivity without limits.', 'Fragmentation.']:
            self.assertIn('[poster fragment]', cli('-', stdin=phrase).stdout)
        for text in ['This number is the catch.', 'What about the future of work?']:
            self.assertNotIn('poster fragment', cli('-', stdin=text).stdout)
        self.assertNotIn('unclear reference', cli('-', stdin='We waited.\nThis number is the catch.').stdout)
        self.assertEqual(cli('-', stdin='  ').returncode, 2)


if __name__ == '__main__':
    unittest.main()
