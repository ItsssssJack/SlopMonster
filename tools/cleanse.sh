#!/usr/bin/env bash
# Keep the public shell entry point usable from any working directory.
exec python3 "$(dirname "$0")/cleanse.py" "$@"
