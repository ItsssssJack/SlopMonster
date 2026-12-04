"""Drive the setup screens without a network or a user's installation."""
import curses
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import install_tui as ui


class Screen:
    def __init__(self, keys):
        self.keys = iter(keys)
        self.frames = []
        self.size = (24, 80)

    def getmaxyx(self):
        return self.size

    def erase(self):
        self.lines = []

    def addnstr(self, y, x, text, n, *attrs):
        self.lines.append(text[:n])

    def refresh(self):
        self.frames.append(tuple(self.lines))

    def getch(self):
        key = next(self.keys)
        if isinstance(key, tuple):
            self.size = key
            return curses.KEY_RESIZE
        return ord(key) if isinstance(key, str) else key


def drive(keys, prefix):
    screen = Screen(keys)
    with patch.object(curses, 'curs_set'):
        commands = ui.wizard(screen, 'v0.1.0', prefix, prefix / 'skills/slopmonster')
    return commands, screen.frames


class InstallerTests(unittest.TestCase):
    def test_select_models_language_and_review(self):
        with tempfile.TemporaryDirectory() as work:
            prefix = Path(work) / '音声'
            # Enable audio, select tiny and base, set Japanese and review.
            commands, frames = drive('j\nj\nj jj \nj\nja\nj\na', prefix)
            audio, skill = commands
            self.assertEqual(audio[1][2:], ['--prefix', str(prefix), '--model', 'tiny',
                                            '--model', 'base', '--language', 'ja'])
            self.assertEqual(skill[1][-1], 'v0.1.0')
            self.assertIn('  tiny [ja]', frames[-1])
            self.assertIn('  base [ja]', frames[-1])
            self.assertFalse(prefix.exists())

    def test_review_edit_cancel_and_resize(self):
        with tempfile.TemporaryDirectory() as work:
            prefix = Path(work)
            commands, frames = drive([(8, 24), 'a', (9, 40), 'j', 'j', '\n', 27, 'q'], prefix)
            self.assertEqual(commands, [])
            self.assertTrue(any('Resize' in frame[0] for frame in frames))
            self.assertTrue(any('Review' in frame[0] for frame in frames))
            self.assertEqual(list(prefix.iterdir()), [])

    def test_invalid_selection_recoverable(self):
        with tempfile.TemporaryDirectory() as work:
            commands, frames = drive(' j\njjj\nq', Path(work))
            self.assertEqual(commands, [])
            self.assertTrue(any('Select at least one Whisper model.' in frame for frame in frames))
        choices = ui.Choices(skill=False, audio=True, models={'tiny.en', 'tiny'}, language='es')
        with self.assertRaisesRegex(ValueError, 'English-only'):
            ui.command_plan(choices, 'latest', Path('/audio'))
        choices.language = ''
        commands = ui.command_plan(choices, 'latest', Path('/audio'))
        self.assertEqual([label for label, _ in commands], ['Local transcription'])
        self.assertNotIn('--language', commands[0][1])
        with self.assertRaises(ValueError):
            ui.command_plan(ui.Choices(), '--uninstall', Path('/audio'))

    def test_foreign_skill_can_be_skipped_before_audio_download(self):
        with tempfile.TemporaryDirectory() as work:
            prefix = Path(work)
            destination = prefix / 'skills/slopmonster'
            destination.mkdir(parents=True)
            commands, frames = drive('jj\nq', prefix)
            self.assertEqual(commands, [])
            self.assertTrue(any('another installation' in ' '.join(frame) for frame in frames))
            self.assertEqual(list(destination.iterdir()), [])

    def test_noninteractive_launch_makes_no_changes(self):
        with tempfile.TemporaryDirectory() as work:
            p = subprocess.run([sys.executable, ui.__file__, '--prefix', work],
                               stdin=subprocess.DEVNULL, capture_output=True, text=True,
                               env=dict(os.environ, TERM='dumb', CODEX_HOME=work))
            self.assertEqual(p.returncode, 2)
            self.assertIn('tools/install_release.py', p.stderr)
            self.assertEqual(list(Path(work).iterdir()), [])


if __name__ == '__main__':
    unittest.main()
