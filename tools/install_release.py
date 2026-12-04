#!/usr/bin/env python3
"""Install or update the tagged SlopMonster Codex skill on Linux or macOS."""
import argparse
from datetime import datetime, timezone
import fcntl
import os
from pathlib import Path
import re
import subprocess
import tempfile


REPOSITORY = 'https://github.com/ItsssssJack/SlopMonster.git'
NUMBER = r'(?:0|[1-9][0-9]*)'
STABLE = re.compile(rf'v({NUMBER})\.({NUMBER})\.({NUMBER})')
TAG = re.compile(STABLE.pattern + r'(?:-[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*)?')
MARKER = 'slopmonster.releaseinstall'


def git(*args, cwd=None):
    run = subprocess.run(['git', *args], cwd=cwd, text=True, capture_output=True)
    if run.returncode:
        raise ValueError(run.stderr.strip() or 'Git could not verify the installation')
    return run.stdout.strip()


def release(version):
    if version != 'latest':
        version = version if version.startswith('v') else 'v' + version
        if not TAG.fullmatch(version):
            raise ValueError('expected latest or a version such as v0.1.0')
    tags = {}
    for line in git('ls-remote', '--tags', '--refs', REPOSITORY, 'refs/tags/v*').splitlines():
        oid, ref = line.split()
        tags[ref.removeprefix('refs/tags/')] = oid
    if version == 'latest':
        stable = [(tuple(map(int, m.groups())), tag) for tag in tags if (m := STABLE.fullmatch(tag))]
        if not stable:
            raise ValueError(f'no stable release tags found at {REPOSITORY}; see docs/releases.md to use a checkout')
        version = max(stable)[1]
    if version not in tags:
        raise ValueError(f'no published tag {version}')
    return version, tags[version]


def check_install(path):
    if (path.is_symlink() or not (path / '.git').is_dir()
            or git('config', '--local', '--default', 'false', '--get', MARKER, cwd=path) != 'true'
            or git('config', '--local', '--get', 'remote.origin.url', cwd=path) != REPOSITORY):
        raise ValueError(f'{path} belongs to another installation; use its existing manager')


def checkout(path, tag, oid):
    ref = 'refs/tags/' + tag
    git('fetch', '--no-tags', 'origin', ref + ':' + ref, cwd=path)
    if git('rev-parse', ref, cwd=path) != oid:
        raise ValueError(f'{tag} changed during download; inspect the published tag')
    commit = git('rev-parse', ref + '^{commit}', cwd=path)
    git('cat-file', '-e', commit + ':SKILL.md', cwd=path)
    git('switch', '--detach', '--no-overwrite-ignore', commit, cwd=path)
    return commit


def manage(home, version, uninstall):
    path = home / 'skills' / 'slopmonster'
    exists = path.exists() or path.is_symlink()
    if exists:
        check_install(path)
    if uninstall:
        if not exists:
            return 'SlopMonster is already uninstalled.'
        backups = home / 'slopmonster-backups'
        backups.mkdir(exist_ok=True)
        backup = backups / datetime.now(timezone.utc).strftime('slopmonster-%Y%m%dT%H%M%S%fZ')
        path.rename(backup)
        return f'Uninstalled. You can recover the complete checkout at {backup}'

    if exists:
        if git('branch', '--show-current', cwd=path) or git('status', '--porcelain', '--untracked-files=all', cwd=path):
            raise ValueError('installed checkout has a branch or local changes; preserve your work before updating')
        git('describe', '--tags', '--exact-match', 'HEAD', cwd=path)
    tag, oid = release(version)
    if exists:
        commit = checkout(path, tag, oid)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        # Keep partially fetched skills outside the discovery directory.
        with tempfile.TemporaryDirectory(dir=home) as staging:
            clone = Path(staging) / 'checkout'
            git('init', '--quiet', str(clone))
            git('remote', 'add', 'origin', REPOSITORY, cwd=clone)
            commit = checkout(clone, tag, oid)
            git('config', '--local', MARKER, 'true', cwd=clone)
            clone.rename(path)
    return f'Installed {tag} ({commit[:12]}) at {path}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version', nargs='?', help='latest (default), vX.Y.Z, or X.Y.Z')
    parser.add_argument('--uninstall', action='store_true', help='move this managed installation to a backup')
    args = parser.parse_args()
    if args.uninstall and args.version:
        parser.error('choose a version or --uninstall')
    home = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex').expanduser().resolve()
    try:
        home.mkdir(parents=True, exist_ok=True)
        with (home / '.slopmonster-release.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            print(manage(home, args.version or 'latest', args.uninstall))
    except (OSError, ValueError) as error:
        parser.exit(1, f'slopmonster: {error}\n')


if __name__ == '__main__':
    main()
