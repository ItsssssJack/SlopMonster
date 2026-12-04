"""Forward-test a fresh Codex edit on clean drafts and their single-problem variants."""
from pathlib import Path
import subprocess
import tempfile


WRAPPER = Path(__file__).resolve().parents[1] / 'tools' / 'cleanse.sh'
# These pairs differ by one removable opener. Everything after it is intentional.
CASES = {
    'support email': (
        'Send the [signed form](https://example.org/form) by 4 pm Friday.\n\nWe may need another day.',
        'For a seamless review, send'),
    'technical warning': (
        'Disconnect the cable before removing the cover.\n\nThe red light can stay on for 30 seconds.',
        'At the end of the day, disconnect'),
    'personal voice': (
        'I kept the crooked shelf.\n\nHolds my coffee just fine.',
        "Here's the thing. I"),
}


def main():
    failures = 0
    with tempfile.TemporaryDirectory() as work:
        for name, (original, opener) in CASES.items():
            _, rest = original.split(' ', 1)
            for label, draft in [('clean', original), ('one edit', opener + ' ' + rest)]:
                proc = subprocess.run([WRAPPER, '-'], cwd=work, input=draft, text=True, capture_output=True)
                output = proc.stdout.rstrip('\n')
                passed = proc.returncode == 0 and output == original
                print(f'{"PASS" if passed else "FAIL"} {name}, {label}', flush=True)
                if not passed:
                    failures += 1
                    print(proc.stderr if proc.returncode else repr(output), flush=True)
    return int(bool(failures))


if __name__ == '__main__':
    raise SystemExit(main())
