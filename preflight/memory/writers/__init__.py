"""Agent-native memory writers — export Preflight memories to each agent's format.

Each writer knows how to produce memory files in the format that a specific
coding agent reads on startup. Writers handle:
- Format constraints (YAML frontmatter, heading levels, line limits)
- Token budget management (prioritize by importance × recency)
- Deduplication against existing content
- Marker-delimited sections for safe updates

Supported agents:
- Claude Code: MEMORY.md (auto-memory) + per-topic files
- Cursor: .cursor/rules/*.mdc (YAML frontmatter + markdown)
- Codex: AGENTS.md / ~/.codex/instructions.md
- Aider: Convention files referenced in .aider.conf.yml
- Gemini: GEMINI.md
- Generic: Plain markdown (any agent)

.. deprecated::
    Nothing in Preflight uses these writers. ``preflight learn`` writes agent
    context files through ``preflight.learn.writer`` instead.
"""

import warnings

from preflight.memory.writers.base import AgentWriter, ExportResult, MemoryEntry
from preflight.memory.writers.claude_writer import ClaudeCodeMemoryWriter
from preflight.memory.writers.codex_writer import CodexMemoryWriter
from preflight.memory.writers.cursor_writer import CursorMemoryWriter
from preflight.memory.writers.generic_writer import GenericMemoryWriter

warnings.warn(
    "preflight.memory.writers is deprecated and will be removed in a future release; "
    "it has no replacement (preflight learn writes agent context files through "
    "preflight.learn.writer).",
    DeprecationWarning,
    stacklevel=2,
)

__all__ = [
    "AgentWriter",
    "ClaudeCodeMemoryWriter",
    "CodexMemoryWriter",
    "CursorMemoryWriter",
    "ExportResult",
    "GenericMemoryWriter",
    "MemoryEntry",
]
