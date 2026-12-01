#!/usr/bin/env bash

usage() {
    printf 'Usage: bash generate-batch.sh DIRECTORY\n'
}

if [[ $# -eq 1 && ( $1 == -h || $1 == --help ) ]]; then
    usage
    exit 0
fi
if [[ $# -ne 1 || -z $1 ]]; then
    usage >&2
    exit 2
fi

# Resolve the input before changing to the project directory.
if ! input_dir=$(CDPATH= cd -P -- "$1" && pwd -P); then
    printf 'Cannot open input directory: %s\n' "$1" >&2
    exit 2
fi
cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" || exit 2

shopt -s nullglob dotglob
files=()
for file in "$input_dir"/*.[tT][xX][tT]; do
    [[ -f "$file" ]] && files+=("$file")
done
if [[ ${#files[@]} -eq 0 ]]; then
    printf 'No .txt files found in %s\n' "$input_dir" >&2
    exit 2
fi

if [[ -x .venv/Scripts/python.exe ]]; then
    python=.venv/Scripts/python.exe
elif [[ -x .venv/bin/python ]]; then
    python=.venv/bin/python
elif command -v python3 >/dev/null 2>&1; then
    python=python3
elif command -v python >/dev/null 2>&1; then
    python=python
else
    printf 'Python was not found. Set up the project environment first.\n' >&2
    exit 2
fi

trap 'exit 130' INT
trap 'exit 143' TERM

succeeded=0
failed=0
for file in "${files[@]}"; do
    name=${file##*/}
    printf '\nProcessing %s\n' "$name"
    SECONDS=0
    if "$python" -u generate.py -- "$file"; then
        printf 'Done: %s took %d seconds to generate its WAV.\n' "$name" "$SECONDS"
        (( succeeded += 1 ))
    else
        status=$?
        printf 'Failed: %s after %d seconds (Python exit %d).\n' "$name" "$SECONDS" "$status" >&2
        (( failed += 1 ))
    fi
done

printf '\nBatch complete. %d succeeded, %d failed.\n' "$succeeded" "$failed"
[[ $failed -eq 0 ]]
