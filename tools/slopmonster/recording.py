"""Local transcription, rehearsal comparison and timed subtitle export."""
import argparse
from dataclasses import dataclass
from difflib import SequenceMatcher
from html import escape
import json
from pathlib import Path

from .editorial import WORD, read_input


@dataclass(frozen=True)
class WordTime:
    text: str
    start: float
    end: float


def timed_segments(data):
    if not isinstance(data, dict) or not isinstance(data.get('segments'), list):
        raise ValueError('expected a Whisper JSON object containing segments')
    previous = 0
    segments = []
    for index, segment in enumerate(data['segments'], 1):
        if not isinstance(segment, dict) or not isinstance(segment.get('words'), list):
            raise ValueError(f'segment {index}: word timestamps are required')
        words = []
        for item in segment['words']:
            if not isinstance(item, dict):
                raise ValueError(f'segment {index}: invalid word')
            text = item.get('word')
            start, end = item.get('start'), item.get('end')
            if not isinstance(text, str) or not text.strip() or any(ord(c) < 32 for c in text):
                raise ValueError(f'segment {index}: invalid word text')
            if (not all(type(t) in (float, int) and 0 <= t < 360000 for t in (start, end))
                    or start < previous or end < start):
                raise ValueError(f'segment {index}: expected ordered word times in seconds (0 to under 100 hours)')
            words.append(WordTime(text.strip(), start, end))
            previous = end
        if words:
            segments.append(words)
        elif str(segment.get('text', '')).strip():
            raise ValueError(f'segment {index}: text has no timed words')
    if not segments:
        raise ValueError('no timed words in transcript')
    return segments


def transcribe_cli(argv):
    parser = argparse.ArgumentParser(description='Transcribe a local recording on CPU to word-timed JSON.')
    parser.add_argument('audio', type=Path)
    parser.add_argument('--model', required=True, type=Path, help='local faster-whisper model directory')
    parser.add_argument('--language', type=str.lower, help='language code, e.g. en or es; auto or omitted detects the language on multilingual models')
    args = parser.parse_args(argv)
    if not args.audio.is_file() or not args.model.is_dir():
        parser.exit(2, 'transcribe: supply a local audio file and model directory\n')
    if not (args.model / 'tokenizer.json').is_file():
        parser.exit(2, 'transcribe: local model directory must include tokenizer.json\n')
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        parser.exit(2, 'transcribe: install faster-whisper in this Python environment\n')
    try:
        model = WhisperModel(str(args.model.resolve()), device='cpu', compute_type='int8', local_files_only=True)
        language = None if args.language == 'auto' else args.language
        if args.language == 'auto' and len(model.supported_languages) == 1:
            raise ValueError('automatic language detection requires a multilingual model')
        if language and language not in model.supported_languages:
            raise ValueError(f'language {language!r} is unsupported by this model; check the code or use a multilingual model')
        if language and len(model.supported_languages) > 1 and model.hf_tokenizer.token_to_id(f'<|{language}|>') is None:
            raise ValueError(f'this model lacks the language token for {language!r}')
        segments, _ = model.transcribe(str(args.audio), language=language, word_timestamps=True)
        data = {'segments': [{'text': s.text, 'words': [
            {'word': w.word, 'start': float(w.start), 'end': float(w.end)} for w in (s.words or [])
        ]} for s in segments]}
        timed_segments(data)
    except (OSError, RuntimeError, ValueError, TypeError) as error:
        parser.exit(2, f'transcribe: {error}\n')
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


def timestamp(ticks, ass=False):
    base = 100 if ass else 1000
    seconds, fraction = divmod(ticks, base)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if ass:
        return f'{hours}:{minutes:02}:{seconds:02}.{fraction:02}'
    return f'{hours:02}:{minutes:02}:{seconds:02},{fraction:03}'


def rehearsal_cli(argv):
    parser = argparse.ArgumentParser(description='Compare a script to a word-timed Whisper transcript.')
    parser.add_argument('script')
    parser.add_argument('transcript')
    args = parser.parse_args(argv)
    if args.script == args.transcript == '-':
        parser.error('only one input can use stdin')
    try:
        script = read_input(args.script)
        segments = timed_segments(json.loads(read_input(args.transcript)))
    except (OSError, ValueError) as error:
        parser.exit(2, f'rehearsal: {error}\n')
    def tokens(text):
        return WORD.findall(text.replace('’', "'"))

    written = tokens(script)
    spoken = [(token, w) for segment in segments for w in segment for token in tokens(w.text)]
    if not written or not spoken:
        parser.exit(2, 'rehearsal: both inputs need words\n')
    matcher = SequenceMatcher(None, [s.casefold() for s in written],
                              [s.casefold() for s, _ in spoken], autojunk=False)
    changes = 0
    for op, i, j, k, end in matcher.get_opcodes():
        if op == 'equal':
            continue
        changes += 1
        start = spoken[k][1].start if k < len(spoken) else spoken[-1][1].end
        stop = spoken[end - 1][1].end if end > k else start
        print(f'{timestamp(round(start * 1000))} – {timestamp(round(stop * 1000))} [{op}]')
        print('  script: ' + (' '.join(written[i:j]) or '(none)'))
        print('  transcript: ' + (' '.join(s for s, _ in spoken[k:end]) or '(none)'))
    print(f'{changes} passages to replay')
    return int(bool(changes))


ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,48,&H0000FFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,36,36,48,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""


def caption_groups(segments):
    for segment in segments:
        group = []
        for word in segment:
            if group and (len(group) >= 8 or round(word.start - group[-1].end, 6) >= 0.6):
                yield group
                group = []
            group.append(word)
        if group:
            yield group


def karaoke(words):
    parts = []
    previous = round(words[0].start * 100)
    for i, word in enumerate(words):
        start, end = round(word.start * 100), round(word.end * 100)
        if i:
            parts.append(r'{\k%d}\h' % (start - previous) if start > previous else ' ')
        text = word.text.replace('\\', '\\\u2060').replace('{', r'\{').replace('}', r'\}')
        parts.append(r'{\kf%d}' % (end - start) + text)
        previous = end
    return ''.join(parts)


def captions_cli(argv):
    parser = argparse.ArgumentParser(description='Export SRT captions or karaoke ASS from word-timed JSON.')
    parser.add_argument('transcript')
    parser.add_argument('--format', choices=['srt', 'ass'], required=True)
    args = parser.parse_args(argv)
    try:
        segments = timed_segments(json.loads(read_input(args.transcript)))
    except (ValueError, OSError) as error:
        parser.exit(2, f'captions: {error}\n')
    ass = args.format == 'ass'
    scale = 100 if ass else 1000
    groups = list(caption_groups(segments))
    if any(round(g[-1].end * scale) <= round(g[0].start * scale) for g in groups):
        parser.exit(2, 'captions: cue is too short for this format; check its word timings\n')
    if ass:
        print(ASS_HEADER)
    for i, words in enumerate(groups, 1):
        start = round(words[0].start * scale)
        end = round(words[-1].end * scale)
        if ass:
            print(f'Dialogue: 0,{timestamp(start, True)},{timestamp(end, True)},Default,,0,0,0,,{karaoke(words)}')
        else:
            print(i, f'{timestamp(start)} --> {timestamp(end)}',
                  escape(' '.join(w.text for w in words), quote=False), '', sep='\n')
    return 0
