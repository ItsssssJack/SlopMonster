#!/usr/bin/env python3
"""Choose a tagged Codex skill and optional local transcription models."""
import argparse
import curses
from dataclasses import dataclass, field
import os
import signal
from pathlib import Path
import subprocess
import sys
import textwrap

from install_release import TAG, check_install
import setup_whisper as whisper


@dataclass
class Choices:
    skill: bool = True
    audio: bool = False
    models: set = field(default_factory=set)
    language: str = ''

    def selections(self):
        if self.audio and not self.models:
            raise ValueError('Select at least one Whisper model.')
        if not (self.skill or self.audio):
            raise ValueError('Select the Codex skill or local transcription.')
        return [whisper.select_model(name, self.language or None)
                for name in whisper.MODELS if self.audio and name in self.models]


def command_plan(choices, tag, prefix):
    selected = choices.selections()
    if choices.skill and tag != 'latest' and not TAG.fullmatch(tag if tag.startswith('v') else 'v' + tag):
        raise ValueError('Use --tag latest or a release such as v0.1.0.')
    commands = []
    # Apply audio first. Updating a managed skill can replace this running checkout.
    if selected:
        args = [sys.executable, str(whisper.ROOT / 'tools/setup_whisper.py'), '--prefix', str(prefix)]
        for model, _ in selected:
            args.extend(['--model', model])
        if choices.language:
            args.extend(['--language', choices.language])
        commands.append(('Local transcription', args))
    if choices.skill:
        commands.append(('Codex skill', [sys.executable, str(whisper.ROOT / 'tools/install_release.py'), '--', tag]))
    return commands


def menu(screen, title, rows, hint, message='', cursor=0, *, typing=False, wrap=False):
    """Return a key and the focused row. Repaint on resize, including small terminals."""
    while True:
        height, width = screen.getmaxyx()
        screen.erase()
        if height < 9 or width < 40:
            screen.addnstr(0, 0, 'Resize to 40 x 9, or press q to quit.', max(0, width - 1))
        else:
            screen.addnstr(0, 1, 'SlopMonster / ' + title, width - 2, curses.A_BOLD)
            visible = ([part for line in rows for part in textwrap.wrap(line, width - 5)]
                       if wrap else rows)
            cursor = min(cursor, len(visible) - 1)
            notes = textwrap.wrap(message, width - 2)[:max(1, height - 7)]
            count = height - 5 - max(1, len(notes))
            first = max(0, min(cursor - count // 2, len(visible) - count))
            for y, row in enumerate(visible[first:first + count], 2):
                active = y - 2 + first == cursor
                screen.addnstr(y, 1, ('> ' if active else '  ') + row, width - 2,
                               curses.A_REVERSE if active else curses.A_NORMAL)
            for index, line in enumerate(notes):
                screen.addnstr(height - 2 - len(notes) + index, 1, line, width - 2, curses.A_BOLD)
            screen.addnstr(height - 2, 1, hint, width - 2)
        screen.refresh()
        key = screen.getch()
        if key in (ord('q'), 27):
            return key, cursor
        if key == curses.KEY_RESIZE or height < 9 or width < 40:
            continue
        if key == curses.KEY_UP or (not typing and key == ord('k')):
            cursor = max(0, cursor - 1)
        elif key == curses.KEY_DOWN or (not typing and key == ord('j')):
            cursor = min(len(visible) - 1, cursor + 1)
        else:
            return key, cursor


ACTIVATE = (ord(' '), 10, 13, curses.KEY_ENTER)


def choose_language(screen, current):
    options = ['', 'auto', *sorted(whisper.LANGUAGES)]
    query = ''
    cursor = options.index(current)
    while True:
        matches = [code for code in options if code.startswith(query)]
        labels = [code or 'Model default (English or automatic)' for code in matches]
        key, cursor = menu(screen, 'Spoken language', labels or ['No matching code'],
                           'Type code | Enter choose | Esc back', 'Filter: ' + query, cursor, typing=True)
        if key == 27:
            return current
        if key in ACTIVATE and matches:
            return matches[cursor]
        if key in (curses.KEY_BACKSPACE, 127, 8):
            query = query[:-1]
        elif 97 <= key <= 122:
            query += chr(key)
        cursor = 0


def choose_models(screen, choices, prefix):
    cursor = 0
    names = list(whisper.MODELS)
    while True:
        rows = []
        for name, spec in whisper.MODELS.items():
            kind = 'English' if name.endswith('.en') else 'Multi'
            present = all((prefix / name / file).is_file() for file in spec['files'])
            mark = 'x' if name in choices.models else ' '
            rows.append(f"[{mark}] {name:15} {spec['bytes'] / 1e6:4.0f} MB  {kind}"
                        + ('  On disk' if present else ''))
        size = sum(whisper.MODELS[name]['bytes'] for name in choices.models)
        key, cursor = menu(screen, 'Whisper models', rows, 'Space toggle | Enter done | Esc back',
                           f'{len(choices.models)} selected / {size / 1e6:.0f} MB', cursor)
        if key in (27, ord('q'), 10, 13, curses.KEY_ENTER):
            return
        if key == ord(' '):
            choices.models.symmetric_difference_update([names[cursor]])


def wizard(screen, tag, prefix, destination):
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    choices = Choices()
    cursor = 0
    message = ''
    while True:
        rows = [f"[{'x' if choices.skill else ' '}] Codex skill ({tag})",
                f"[{'x' if choices.audio else ' '}] Local transcription"]
        if choices.audio:
            rows.extend([f'Whisper models ({len(choices.models)} selected)',
                         'Spoken language: ' + (choices.language or 'model default')])
        rows.append('Review installation')
        key, cursor = menu(screen, 'Install', rows, 'Up/Down move | Enter select | q quit', message, cursor)
        if key in (ord('q'), 27):
            return []
        if key not in ACTIVATE:
            continue
        message = ''
        if cursor == 0:
            choices.skill = not choices.skill
        elif cursor == 1:
            choices.audio = not choices.audio
        elif cursor == len(rows) - 1:
            try:
                commands = command_plan(choices, tag, prefix)
                if choices.skill and (destination.exists() or destination.is_symlink()):
                    check_install(destination)
            except (OSError, ValueError) as error:
                message = str(error)
                continue
            lines = []
            if choices.audio:
                size = sum(whisper.MODELS[name]['bytes'] for name in choices.models)
                lines.extend([f'Audio directory: {prefix}', f'Model files: {size / 1e6:.0f} MB total'])
                lines.extend(f'{name} [{language}]' for name, language in choices.selections())
            if choices.skill:
                lines.extend([f'Skill release: {tag}', f'Install to: {destination}'])
            focus = 0
            while True:
                action, focus = menu(screen, 'Review', lines, 'a apply | Esc edit | q quit',
                                     cursor=focus, wrap=True)
                if action == ord('a'):
                    return commands
                if action == ord('q'):
                    return []
                if action == 27:
                    break
        elif cursor == 2:
            choose_models(screen, choices, prefix)
        else:
            choices.language = choose_language(screen, choices.language)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tag', default='latest', help='latest stable release or exact version')
    parser.add_argument('--prefix', type=Path, default=Path.home() / '.local/share/slopmonster/whisper',
                        help='dedicated directory for the optional audio environment and models')
    args = parser.parse_args()
    if not (sys.stdin.isatty() and sys.stdout.isatty()) or os.environ.get('TERM') in (None, '', 'dumb'):
        parser.exit(2, 'Use an interactive terminal or run tools/install_release.py and tools/setup_whisper.py directly.\n')
    if sys.version_info[:2] < (3, 11):
        parser.exit(2, 'Use Python 3.11 or newer for interactive setup.\n')
    prefix = args.prefix.expanduser().resolve()
    home = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex').expanduser().resolve()
    def terminate(signum, frame):
        raise SystemExit(128 + signum)

    try:
        previous = signal.signal(signal.SIGTERM, terminate)
        try:
            commands = curses.wrapper(wizard, args.tag, prefix, home / 'skills/slopmonster')
        finally:
            signal.signal(signal.SIGTERM, previous)
        for label, command in commands:
            print(f'Installing {label}...', flush=True)
            result = subprocess.run(command)
            if result.returncode:
                parser.exit(1, f'{label} setup stopped. Review the error above and rerun setup to retry.\n')
        print('Setup complete.' if commands else 'Setup cancelled.')
    except KeyboardInterrupt:
        parser.exit(130, 'Setup interrupted.\n')
    except (OSError, curses.error) as error:
        parser.exit(1, f'Setup failed: {error}\n')


if __name__ == '__main__':
    main()
