"""Run an independent Codex edit and emit only its final answer as copy."""
from pathlib import Path
import subprocess
import sys
from slopmonster.codex_pass import final_reply, find_codex, timeout_seconds


PROMPT = Path(__file__).resolve().parents[1] / 'prompts' / 'cleanse.txt'
MARKER = '<<<SLOPMONSTER-NOTES>>>'


def emit_copy(reply):
    lines = reply.splitlines(keepends=True)
    markers = [i for i, line in enumerate(lines) if line.rstrip('\r\n') == MARKER]
    if len(markers) > 1:
        raise ValueError('multiple notes markers in final answer; cannot separate copy from notes')
    if not markers:
        print(f'cleanse: WARNING no {MARKER} line. Check the tail for change notes.', file=sys.stderr)
        body, notes = reply, ''
    else:
        split = markers[0]
        body = ''.join(lines[:split]).rstrip('\r\n')
        notes = ''.join(lines[split + 1:]).strip()
    if not body.strip():
        raise ValueError('Codex returned no edited copy')
    print(body.rstrip('\r\n'))
    if notes:
        print(f'cleanse: what changed -\n{notes}', file=sys.stderr)


def main(args):
    if len(args) > 1:
        print('usage: cleanse.sh [FILE|-]', file=sys.stderr)
        return 64
    try:
        draft = (Path(args[0]).read_text(encoding='utf-8') if args and args[0] != '-'
                 else sys.stdin.buffer.read().decode('utf-8'))
        if not draft.strip():
            raise ValueError('draft is empty')
    except (OSError, ValueError) as error:
        print(f'cleanse: cannot read draft: {error}', file=sys.stderr)
        return 66
    try:
        timeout = timeout_seconds()
        prompt = PROMPT.read_text(encoding='utf-8').rstrip() + '\n\n' + draft
        codex = find_codex()
        if not codex:
            print('cleanse: codex CLI missing. Paste stdout into a fresh Codex session.', file=sys.stderr)
            print(prompt)
            return 127
        emit_copy(final_reply(codex, prompt, timeout))
        return 0
    except subprocess.CalledProcessError as error:
        return error.returncode if error.returncode > 0 else 128 - error.returncode
    except subprocess.TimeoutExpired:
        print(f'cleanse: timed out after {timeout}s', file=sys.stderr)
        return 124
    except (OSError, ValueError) as error:
        print(f'cleanse: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
