"""Bounded Codex subprocess shared by editing and reader checks."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile


def find_codex():
    return shutil.which('codex') or shutil.which(str(Path.home() / '.local/bin/codex'))


def timeout_seconds():
    seconds = os.environ.get('TIMEOUT', '180')
    if not seconds.isascii() or not seconds.isdecimal() or int(seconds) <= 0:
        raise ValueError('TIMEOUT must be a positive number of seconds')
    return int(seconds)


def final_reply(codex, prompt, timeout, *, schema=None):
    with tempfile.TemporaryDirectory() as tmp:
        answer = Path(tmp) / 'answer'
        command = [codex, 'exec', '--skip-git-repo-check', '--sandbox', 'read-only']
        if schema is not None:
            schema_path = Path(tmp) / 'schema.json'
            schema_path.write_text(json.dumps(schema), encoding='utf-8')
            command += ['--ephemeral', '--ignore-user-config', '--disable', 'shell_tool',
                        '-c', 'project_doc_max_bytes=0', '-c', 'web_search="disabled"',
                        '--output-schema', str(schema_path)]
        # The transcript can contain the entire input. Only the dedicated final
        # message file can supply copy. Keep diagnostics available on failure.
        with tempfile.TemporaryFile() as diagnostics:
            process = subprocess.Popen(
                command + ['--output-last-message', str(answer), '-'],
                cwd=tmp if schema is not None else None,
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=diagnostics,
                start_new_session=True,
            )
            try:
                process.communicate(prompt.encode('utf-8'), timeout=timeout)
            finally:
                if process.returncode is None:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()
            if process.returncode:
                diagnostics.seek(0)
                shutil.copyfileobj(diagnostics, sys.stderr.buffer)
                raise subprocess.CalledProcessError(process.returncode, command)
        if not answer.is_file():
            raise ValueError('Codex did not write a final message')
        return answer.read_text(encoding='utf-8')
