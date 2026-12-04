"""Exercise the real release installer against an isolated local Git remote."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


INSTALL = Path(__file__).resolve().parents[1] / 'tools' / 'install_release.py'


class ReleaseInstallTests(unittest.TestCase):
    def test_release_lifecycle(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            repo = root / 'upstream'
            home = root / 'codex'
            env = dict(os.environ, HOME=work, CODEX_HOME=str(home), GIT_CONFIG_NOSYSTEM='1',
                       GIT_CONFIG_GLOBAL=str(root / 'gitconfig'))

            def git(*args):
                return subprocess.check_output(['git', *args], cwd=root, env=env, text=True).strip()

            def install(*args, expected=0):
                p = subprocess.run([sys.executable, INSTALL, *args], cwd=root, env=env,
                                   text=True, capture_output=True)
                self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
                return p.stdout

            git('init', '-q', str(repo))
            git('config', '--global', 'user.email', 'test@example.org')
            git('config', '--global', 'user.name', 'Test')
            git('config', '--global', f'url.{repo.as_uri()}.insteadOf', 'https://github.com/ItsssssJack/SlopMonster.git')
            install(expected=1)
            self.assertFalse((home / 'skills/slopmonster').exists())
            for tag in ('v0.1.0', 'v0.9.0', 'v0.10.0', 'v1.0.0-rc.1'):
                (repo / 'SKILL.md').write_text(tag)
                git('-C', str(repo), 'add', 'SKILL.md')
                git('-C', str(repo), 'commit', '-qm', tag)
                git('-C', str(repo), 'tag', '-a', tag, '-m', tag)
            skill = home / 'skills/slopmonster'
            install('0.1.0')
            self.assertEqual((skill / 'SKILL.md').read_text(), 'v0.1.0')
            install()
            install('latest')
            self.assertEqual((skill / 'SKILL.md').read_text(), 'v0.10.0')
            install('missing', expected=1)
            install('v7.0.0', expected=1)
            self.assertEqual((skill / 'SKILL.md').read_text(), 'v0.10.0')
            install('v1.0.0-rc.1')
            install('v0.1.0')
            (skill / 'SKILL.md').write_text('my edits')
            install(expected=1)
            install('--uninstall')
            self.assertFalse(skill.exists())
            self.assertEqual(next((home / 'slopmonster-backups').glob('*/SKILL.md')).read_text(), 'my edits')
            skill.symlink_to(repo, target_is_directory=True)
            install(expected=1)
            install('--uninstall', expected=1)
            self.assertTrue(skill.is_symlink())


if __name__ == '__main__':
    unittest.main()
