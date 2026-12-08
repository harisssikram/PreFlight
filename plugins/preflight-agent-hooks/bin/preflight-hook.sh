#!/bin/sh
set -u

if [ -n "${PREFLIGHT_BIN:-}" ] && [ -x "$PREFLIGHT_BIN" ]; then
    exec "$PREFLIGHT_BIN" init hook ensure
fi

if command -v preflight >/dev/null 2>&1; then
    exec preflight init hook ensure
fi

home=${HOME:-}
for prefix in \
    "$home/.local/bin" \
    "$home/.local/share/uv/tools/preflight-context/bin" \
    "${PIPX_HOME:-$home/.local/pipx}/venvs/preflight-context/bin" \
    "/opt/homebrew/bin" \
    "/usr/local/bin"
do
    for executable in preflight preflight.exe
    do
        candidate="$prefix/$executable"
        if [ -x "$candidate" ]; then
            exec "$candidate" init hook ensure
        fi
    done
done

try_python() {
    candidate=$1
    if command -v "$candidate" >/dev/null 2>&1; then
        candidate=$(command -v "$candidate")
    elif [ ! -x "$candidate" ]; then
        return
    fi
    # -P keeps the current directory (the user's project) off sys.path, so only
    # an installed preflight is imported. Interpreters older than 3.11 reject -P
    # and are skipped; preflight-context needs 3.11+ anyway.
    if "$candidate" -P -c 'import preflight' >/dev/null 2>&1; then
        exec "$candidate" -P -m preflight.cli init hook ensure
    fi
}

try_python "${PREFLIGHT_PYTHON:-}"
try_python python3
try_python python

printf '%s\n' "preflight: CLI not found; install with 'uv tool install .' or set PREFLIGHT_BIN; compression hooks are inactive." >&2
exit 0
