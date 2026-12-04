"""Offline recovery and integrity checks for the optional model setup."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import setup_whisper


class SetupTests(unittest.TestCase):
    def test_cli_discovery_and_invalid_selection_leave_prefix_untouched(self):
        with tempfile.TemporaryDirectory() as work:
            prefix = Path(work) / 'whisper'
            cli = [sys.executable, setup_whisper.__file__, '--prefix', str(prefix)]
            models = subprocess.check_output([*cli, '--list-models'], text=True)
            self.assertEqual({line.split()[0] for line in models.splitlines()}, set(setup_whisper.MODELS))
            languages = subprocess.check_output([*cli, '--list-languages'], text=True)
            self.assertIn('es', languages.split())
            result = subprocess.run([*cli, '--model', 'small.en', '--language', 'es'],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('English-only', result.stderr)
            self.assertFalse(prefix.exists())

    def test_partial_download_and_offline_reuse(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            src, dst = root / 'source', root / 'model'
            src.mkdir()
            blobs = {'config.json': b'config', 'model.bin': b'weights'}
            hashes = {k: hashlib.sha256(v).hexdigest() for k, v in blobs.items()}
            for name, blob in blobs.items():
                (src / name).write_bytes(blob)
            (src / 'model.bin').write_bytes(b'wrong')

            def download(url, timeout):
                return (src / url.rsplit('/', 1)[1].split('?')[0]).open('rb')

            spec = {'repository': 'test/model', 'revision': 'pinned', 'files': hashes}
            with patch.object(setup_whisper, 'urlopen', side_effect=download) as fetch:
                with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                    setup_whisper.install_model(dst, spec)
                self.assertEqual(list(dst.iterdir()), [dst / 'config.json'])
                (src / 'model.bin').write_bytes(blobs['model.bin'])
                setup_whisper.install_model(dst, spec)
                self.assertEqual(fetch.call_count, 3)
                setup_whisper.install_model(dst, spec)
                self.assertEqual(fetch.call_count, 3)

    def test_selection(self):
        for model, lang, expected in [
            (None, None, ('tiny.en', 'en')), (None, 'es', ('tiny', 'es')),
            (None, 'auto', ('tiny', 'auto')), ('small', None, ('small', 'auto')),
            ('base.en', None, ('base.en', 'en')), ('medium', 'fr', ('medium', 'fr')),
            ('large-v3', 'yue', ('large-v3', 'yue')),
        ]:
            self.assertEqual(setup_whisper.select_model(model, lang), expected)
        for model, lang in [('tiny.en', 'es'), ('base.en', 'auto'), ('tiny', 'yue'), ('tiny', 'foo')]:
            with self.assertRaises(ValueError):
                setup_whisper.select_model(model, lang)

    def test_unrelated_prefix_is_preserved(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            file = root / 'user.txt'
            file.write_text('keep')
            with self.assertRaisesRegex(ValueError, 'already contains files'):
                setup_whisper.setup(root, [('tiny.en', 'en')])
            self.assertEqual(list(root.iterdir()), [file])


if __name__ == '__main__':
    unittest.main()
