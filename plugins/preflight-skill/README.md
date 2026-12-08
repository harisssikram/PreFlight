# preflight-skill

An [Agent Skill](https://agentskills.io) that teaches a coding agent when and how
to add `preflight-context` to an app: the job words it fires on (cut input tokens,
trim tool outputs, fit a context window), the one `compress()` call, the
zero-network check, and what not to do. The skill body is `skills/preflight/SKILL.md`;
the repo-root copy at `/skills/preflight/SKILL.md` is the same file, kept in step
by `tests/test_plugin_manifests.py`.

Install:

- Claude Code: from the project root, run `claude --plugin-dir ./plugins/preflight-skill`.
- Other agents can load `skills/preflight/SKILL.md` from this checkout.
