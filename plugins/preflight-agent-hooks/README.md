# Preflight agent hooks

This plugin exposes lightweight startup hooks for Claude Code and GitHub Copilot CLI.

The hooks resolve and call:

```bash
preflight init hook ensure
```

That hidden helper checks for a matching durable `preflight init` deployment and starts it if needed.

When `CLAUDE_PLUGIN_ROOT` points to a readable launcher, resolution order is
`PREFLIGHT_BIN`, `preflight` on `PATH`, then `preflight` and
`preflight.exe` in `$HOME/.local/bin`, `$HOME/.local/share/uv/tools/preflight-context/bin`,
`${PIPX_HOME:-$HOME/.local/pipx}/venvs/preflight-context/bin`, `/opt/homebrew/bin`, and
`/usr/local/bin`. If no executable is found, `PREFLIGHT_PYTHON`, `python3`, and
`python` are checked for an importable `preflight` module and invoked as
`python -m preflight.cli init hook ensure`.

Set `PREFLIGHT_BIN` or `PREFLIGHT_PYTHON` to override discovery. An absent CLI emits
one actionable diagnostic and exits successfully, so the host hook remains
nonblocking. Without a readable launcher, the hook runs bare
`preflight init hook ensure` from `PATH` with none of the discovery above. Copilot
CLI on Windows uses the manifest's `powershell` entry, which does the same.
