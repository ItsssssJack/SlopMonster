#!/usr/bin/env bash
# Exercise the public entry point from outside the repo. No model calls.
set -eu
cleanse="$(cd "$(dirname "$0")/../tools" && pwd)/cleanse.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
export PATH="$tmp:$PATH"
cat > codex <<'MOCK'
#!/usr/bin/env bash
set -eu
[[ "$1 $2 $3 $4 $5 $7" == 'exec --skip-git-repo-check --sandbox read-only --output-last-message -' ]]
cat > received
echo 'codex'
echo 'TRANSCRIPT'
echo 'tokens used' >&2
case "${MODE:-copy}" in
  fail) echo 'provider failed' >&2; exit 42 ;;
  timeout) sleep 20 ;;
  missing) exit 0 ;;
  *) cat response > "$6" ;;
esac
MOCK
chmod +x codex

status() {
    local expected="$1" rc=0
    shift
    "$@" > out 2> err || rc=$?
    [[ "$rc" == "$expected" ]] || { cat err >&2; echo "expected $expected, got $rc" >&2; exit 1; }
}

marker='<<<SLOPMONSTER-NOTES>>>'
printf 'Edit this draft.\n' > 'input draft'
printf '    An indented line.\n\n---\ncodex\ntokens used\nKeep %s inline.\n' "$marker" > expected
{ cat expected; printf '\n\n%s\n- shortened opener\n' "$marker"; } > response
status 0 "$cleanse" 'input draft'
cmp expected out
grep -q 'shortened opener' err
grep -q '^Edit this draft\.$' received
grep -q 'TEXT TO EDIT' received

printf 'Only copy.\n' > response
status 0 "$cleanse" - < 'input draft'
cmp response out
grep -q WARNING err

printf 'Only copy.\n%s\n' "$marker" > response
status 0 "$cleanse" < 'input draft'
[[ ! -s err ]]
printf '%s\n- notes only\n' "$marker" > response
status 1 "$cleanse" 'input draft'
[[ ! -s out ]]
printf 'Copy.\n%s\nMore copy.\n%s\n- note\n' "$marker" "$marker" > response
status 1 "$cleanse" 'input draft'
[[ ! -s out ]]
grep -q 'multiple notes markers' err
status 1 env MODE=missing "$cleanse" 'input draft'
[[ ! -s out ]]
status 42 env MODE=fail "$cleanse" 'input draft'
[[ ! -s out ]]
grep -q 'provider failed' err
status 124 env MODE=timeout TIMEOUT=1 "$cleanse" 'input draft'
[[ ! -s out ]]
status 66 "$cleanse" missing-file
status 66 "$cleanse" - < /dev/null
status 1 env TIMEOUT=invalid "$cleanse" 'input draft'
grep -q TIMEOUT err
status 64 "$cleanse" 'input draft' extra
# Force both executable lookups to miss, independent of the host installation.
status 127 python3 - "${cleanse%.sh}.py" <<'PYTEST'
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

sys.argv = [sys.argv[1], 'input draft']
sys.path.insert(0, str(Path(sys.argv[0]).parent))
with patch('shutil.which', return_value=None):
    runpy.run_path(sys.argv[0], run_name='__main__')
PYTEST
grep -q 'Edit this draft' out
grep -q 'codex CLI missing' err
echo 'all cleanse tests passed'
