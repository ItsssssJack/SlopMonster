"""Public CLI regression cases for read-aloud advice and local recording workflows."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = [sys.executable, str(Path(__file__).resolve().parents[1] / 'tools' / 'deslop.py')]


def cli(*args, stdin=None):
    return subprocess.run([*CLI, *args], input=stdin, text=True, capture_output=True)


def transcript(*words):
    return json.dumps({'segments': [{'text': 'stale segment wording', 'words': [
        {'start': start, 'end': end, 'word': word} for start, end, word in words]}]})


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
                hit = cli('speech', '-', stdin=flagged)
                self.assertEqual(hit.returncode, 0)
                self.assertIn(f'[{label}]', hit.stdout)
                self.assertNotIn(f'[{label}]', cli('speech', '-', stdin=clean).stdout)
        r = cli('speech', '-', stdin='We tried.\nIt changes everything.')
        self.assertIn('-:2 [unclear reference] It changes everything.', r.stdout)
        for phrase in ['Productivity without limits.', 'Fragmentation.']:
            self.assertIn('[poster fragment]', cli('speech', '-', stdin=phrase).stdout)
        for text in ['This number is the catch.', 'What about the future of work?']:
            self.assertNotIn('poster fragment', cli('speech', '-', stdin=text).stdout)
        self.assertNotIn('unclear reference', cli('speech', '-', stdin='We waited.\nThis number is the catch.').stdout)
        self.assertEqual(cli('speech', '-', stdin='  ').returncode, 2)

    def test_corrected_caption_text_and_pauses(self):
        data = transcript((0, .4, ' Ada'), (.55, 1, 'speaks.'), (3, 3.75, 'Again!'))
        srt = cli('captions', '-', '--format', 'srt', stdin=data)
        self.assertEqual(srt.returncode, 0)
        self.assertEqual(srt.stdout, '1\n00:00:00,000 --> 00:00:01,000\nAda speaks.\n\n'
                                     '2\n00:00:03,000 --> 00:00:03,750\nAgain!\n\n')
        ass = cli('captions', '-', '--format', 'ass', stdin=data)
        self.assertEqual(ass.returncode, 0)
        self.assertIn(r'{\kf40}Ada{\k15}\h{\kf45}speaks.', ass.stdout)
        self.assertIn(r'0:00:03.00,0:00:03.75,Default,,0,0,0,,{\kf75}Again!', ass.stdout)
        self.assertNotIn('stale', ass.stdout)

    def test_rehearsal_edits_and_replay_times(self):
        data = transcript((0, .4, 'We'), (.4, .6, 'will'), (.7, 1.1, 'ship'), (2.5, 3, 'Monday.'))
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / 'take.json'
            path.write_text(data)
            r = cli('rehearsal', '-', path, stdin='We may ship Friday.')
            self.assertEqual(r.returncode, 1)
            self.assertIn('00:00:00,400 – 00:00:00,600 [replace]\n  script: may\n  transcript: will', r.stdout)
            self.assertIn('00:00:02,500', r.stdout)
            self.assertEqual(cli('rehearsal', '-', path, stdin='We will ship MONDAY!').returncode, 0)
            tail = cli('rehearsal', '-', path, stdin='We will ship Monday afternoon.')
            self.assertIn('00:00:03,000 – 00:00:03,000 [delete]', tail.stdout)
        self.assertEqual(cli('rehearsal', '-', '-').returncode, 2)

    def test_invalid_transcript_fails_before_output(self):
        for data in ['[]', '{', '{"segments":[{"text":"Hello"}]}',
                     transcript((1, 2, 'one'), (1.5, 3, 'two')), transcript((-1, 2, 'bad')),
                     transcript((0, .1, '\nline')), transcript((True, 1, 'bad'))]:
            r = cli('captions', '-', '--format', 'ass', stdin=data)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, '')
            self.assertNotIn('Traceback', r.stderr)
        too_short = cli('captions', '-', '--format', 'ass', stdin=transcript((1, 1.001, 'Blink')))
        self.assertEqual(too_short.returncode, 2)
        self.assertEqual(too_short.stdout, '')

    def test_local_backend_contract(self):
        # Exercise the optional dependency through the real CLI without a CI model download.
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            (folder / 'tokenizer.json').write_text('{}')
            audio = folder / 'example.wav'
            audio.touch()
            (folder / 'faster_whisper.py').write_text("""from types import SimpleNamespace
class ClockValue(float):
    pass
class WhisperModel:
    supported_languages = ["en"]
    def __init__(self, path, *, device, compute_type, local_files_only):
        assert device == 'cpu' and compute_type == 'int8' and local_files_only
    def transcribe(self, audio, *, language, word_timestamps):
        assert language in ('en', None) and word_timestamps
        word = SimpleNamespace(word='Ada', start=ClockValue(0), end=ClockValue(.5))
        return iter([SimpleNamespace(text='Ada', words=[word])]), None
""")
            result = subprocess.run([*CLI, 'transcribe', str(audio), '--model', work, '--language', 'en'],
                                    env=dict(os.environ, PYTHONPATH=work), capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for lang, expected in [('auto', 2), ('EN', 0), ('es', 2)]:
                run = subprocess.run([*CLI, 'transcribe', str(audio), '--model', work, '--language', lang],
                                     env=dict(os.environ, PYTHONPATH=work), capture_output=True, text=True)
                self.assertEqual(run.returncode, expected, run.stderr)
            captions = cli('captions', '-', '--format', 'srt', stdin=result.stdout)
            self.assertEqual(captions.returncode, 0)
            self.assertIn('00:00:00,000 --> 00:00:00,500\nAda', captions.stdout)

    def test_missing_local_audio_and_model(self):
        r = cli('transcribe', '/missing/take.wav', '--model', '/missing/model')
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout, '')


if __name__ == '__main__':
    unittest.main()
