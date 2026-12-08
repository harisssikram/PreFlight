"""AutoGen integration for Preflight.

This module provides tool output compression for AutoGen agents,
wrapping FunctionTool instances so their outputs are automatically
compressed before entering the agent's model context.

Components:
    - PreflightToolWrapper: Wraps a single AutoGen FunctionTool with compression
    - wrap_tools_with_preflight: Wraps multiple tools at once
    - ToolCompressionMetrics: Per-invocation metrics dataclass
    - ToolMetricsCollector: Aggregates metrics across all invocations

Example:
    from autogen_agentchat.agents import AssistantAgent
    from autogen_core.tools import FunctionTool
    from preflight.integrations.autogen import wrap_tools_with_preflight

    def search_db(query: str) -> str:
        return json.dumps(results)

    tool = FunctionTool(search_db, description="Search the database")
    wrapped = wrap_tools_with_preflight([tool])

    agent = AssistantAgent(name="researcher", tools=wrapped, ...)

Install: pip install . autogen-agentchat
"""

from .agents import (
    PreflightToolWrapper,
    ToolCompressionMetrics,
    ToolMetricsCollector,
    get_tool_metrics,
    reset_tool_metrics,
    wrap_tools_with_preflight,
)

__all__ = [
    "PreflightToolWrapper",
    "ToolCompressionMetrics",
    "ToolMetricsCollector",
    "wrap_tools_with_preflight",
    "get_tool_metrics",
    "reset_tool_metrics",
]
