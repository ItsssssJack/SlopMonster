#!/usr/bin/env python3
"""Set up SlopMonster's optional local CPU transcriber on Linux or macOS."""
import argparse
import fcntl
import hashlib
import json
from http.client import HTTPException
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
MODELS = json.loads((ROOT / 'tools/slopmonster/whisper_models.json').read_text(encoding='utf-8'))

# Language tokens in the pinned faster-whisper backend. Cantonese was added in v3.
LANGUAGES = frozenset("""
af am ar as az ba be bg bn bo br bs ca cs cy da de el en es et eu fa fi fo fr gl gu
ha haw he hi hr ht hu hy id is it ja jw ka kk km kn ko la lb ln lo lt lv mg mi mk ml
mn mr ms mt my ne nl nn no oc pa pl ps pt ro ru sa sd si sk sl sn so sq sr su sv sw
ta te tg th tk tl tr tt uk ur uz vi yi yo zh yue
""".split())


def select_model(model, language):
    if language not in (None, 'auto') and language not in LANGUAGES:
        raise ValueError(f'unknown Whisper language code {language!r}; use a code such as es or auto')
    if model is None:
        model = 'tiny.en' if language in (None, 'en') else 'tiny'
    if model.endswith('.en') and language not in (None, 'en'):
        raise ValueError(f'{model} is English-only; choose {model[:-3]} for other languages or detection')
    if language == 'yue' and not model.startswith('large-v3'):
        raise ValueError('Cantonese (yue) needs large-v3 or large-v3-turbo')
    return model, language or ('en' if model.endswith('.en') else 'auto')


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def install_model(directory, spec):
    directory.mkdir(exist_ok=True)
    base = f"https://huggingface.co/{spec['repository']}/resolve/{spec['revision']}/"
    for name, expected in spec['files'].items():
        dest = directory / name
        if dest.is_file() and digest(dest) == expected:
            continue
        print(f'Downloading {name}', flush=True)
        # Keep the last complete file until the replacement verifies.
        with tempfile.TemporaryDirectory(dir=directory) as work:
            part = Path(work) / name
            with urlopen(base + name + '?download=true', timeout=60) as source, part.open('wb') as out:
                shutil.copyfileobj(source, out)
            if digest(part) != expected:
                raise ValueError(f'checksum mismatch for {name}; rerun setup to retry')
            part.replace(dest)


def setup(prefix, selections):
    marker = prefix / '.slopmonster-whisper'
    if not marker.is_file():
        if any(prefix.iterdir()):
            raise ValueError(f'{prefix} already contains files; choose an empty --prefix')
        marker.write_text('SlopMonster local audio setup\n', encoding='utf-8')
    venv = prefix / 'venv'
    python = venv / 'bin' / 'python'
    # Re-running venv also repairs an interrupted initial pip bootstrap.
    subprocess.run([sys.executable, '-I', '-m', 'venv', str(venv)], check=True)
    subprocess.run([python, '-I', '-m', 'pip', '--disable-pip-version-check', 'install',
                    '-r', ROOT / 'requirements-audio.txt'], check=True)
    for model_name, language in selections:
        print(f'Preparing {model_name}', flush=True)
        model = prefix / model_name
        install_model(model, MODELS[model_name])
        subprocess.run([python, '-I', '-c', 'import sys; from faster_whisper import WhisperModel; '
                        'WhisperModel(sys.argv[1], device="cpu", compute_type="int8", local_files_only=True)',
                        model], env=dict(os.environ, HF_HUB_OFFLINE='1'), check=True)
        command = [python, ROOT / 'tools' / 'deslop.py', 'transcribe', 'take.wav',
                   '--model', model, '--language', language]
        print('Local CPU model ready. To transcribe a recording, run:')
        print(shlex.join(map(str, command)) + ' > take.json')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prefix', type=Path, default=Path.home() / '.local/share/slopmonster/whisper',
                        help='dedicated setup directory (default: ~/.local/share/slopmonster/whisper)')
    parser.add_argument('--model', choices=MODELS, action='append', help='model to download; repeat for more models')
    parser.add_argument('--language', type=str.lower, help='spoken language code, e.g. es, or auto for detection')
    info = parser.add_mutually_exclusive_group()
    info.add_argument('--list-languages', action='store_true', help='show supported Whisper language codes')
    info.add_argument('--list-models', action='store_true', help='show model names, languages and download sizes')
    args = parser.parse_args()
    if args.list_languages:
        print(' '.join(sorted(LANGUAGES)))
        return
    if args.list_models:
        for name, spec in MODELS.items():
            kind = 'English only' if name.endswith('.en') else 'multilingual'
            print(f"{name:16} {kind:14} {spec['bytes'] / 1e6:7.0f} MB")
        return
    try:
        selections = [select_model(name, args.language) for name in dict.fromkeys(args.model or [None])]
    except ValueError as error:
        parser.error(str(error))
    if sys.version_info[:2] < (3, 11):
        parser.exit(2, 'Use Python 3.11 or newer (tested with Python 3.12).\n')
    prefix = args.prefix.expanduser().resolve()
    try:
        prefix.mkdir(parents=True, exist_ok=True)
        fd = os.open(prefix, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            setup(prefix, selections)
        finally:
            os.close(fd)
    except (OSError, ValueError, HTTPException, subprocess.CalledProcessError) as error:
        parser.exit(1, f'whisper setup: {error}\n')


if __name__ == '__main__':
    main()
