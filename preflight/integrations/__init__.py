"""Preflight integrations with popular LLM frameworks.

Available integrations:

LangChain (pip install ".[langchain]"):
    - PreflightChatModel: Drop-in wrapper for any LangChain chat model
    - PreflightChatMessageHistory: Automatic conversation compression
    - PreflightDocumentCompressor: Relevance-based document filtering
    - PreflightToolWrapper: Tool output compression for agents
    - StreamingMetricsTracker: Token counting during streaming
    - PreflightLangSmithCallbackHandler: LangSmith trace enrichment

Agno (pip install agno):
    - PreflightAgnoModel: Drop-in wrapper for any Agno model
    - PreflightPreHook/PreflightPostHook: Agent-level hooks for tracking
    - create_preflight_hooks: Convenience function to create hook pairs

CrewAI (pip install . crewai):
    - PreflightToolWrapper: Tool output compression for CrewAI agents
    - wrap_tools_with_preflight: Batch wrapper for CrewAI tools

AutoGen (pip install ".[autogen]"):
    - PreflightToolWrapper: Tool output compression for AutoGen agents
    - wrap_tools_with_preflight: Batch wrapper for AutoGen tools

MCP (Model Context Protocol):
    - PreflightMCPCompressor: Compress MCP tool results
    - compress_tool_result: Simple function for tool compression

Example:
    # LangChain integration
    from preflight.integrations import PreflightChatModel
    # or explicitly:
    from preflight.integrations.langchain import PreflightChatModel

    # Agno integration
    from preflight.integrations import PreflightAgnoModel
    # or explicitly:
    from preflight.integrations.agno import PreflightAgnoModel

    # MCP integration
    from preflight.integrations import compress_tool_result
    # or explicitly:
    from preflight.integrations.mcp import compress_tool_result
"""

# Re-export from langchain subpackage for backwards compatibility
from .langchain import (
    # Retrievers
    CompressionMetrics,
    OptimizationMetrics,
    # Core
    PreflightCallbackHandler,
    # Memory
    PreflightChatMessageHistory,
    PreflightChatModel,
    PreflightDocumentCompressor,
    # LangSmith
    PreflightLangSmithCallbackHandler,
    PreflightRunnable,
    # Agents
    PreflightToolWrapper,
    # Streaming
    StreamingMetrics,
    StreamingMetricsCallback,
    StreamingMetricsTracker,
    ToolCompressionMetrics,
    ToolMetricsCollector,
    # Provider Detection
    detect_provider,
    get_model_name_from_langchain,
    get_preflight_provider,
    get_tool_metrics,
    is_langsmith_available,
    is_langsmith_tracing_enabled,
    langchain_available,
    optimize_messages,
    reset_tool_metrics,
    track_async_streaming_response,
    track_streaming_response,
    wrap_tools_with_preflight,
)

# Re-export from mcp subpackage for backwards compatibility
from .mcp import (
    DEFAULT_MCP_PROFILES,
    MCPCompressionResult,
    MCPToolProfile,
    PreflightMCPClientWrapper,
    PreflightMCPCompressor,
    compress_tool_result,
    compress_tool_result_with_metrics,
    create_preflight_mcp_proxy,
)

# Re-export from agno subpackage (optional dependency)
try:
    from .agno import OptimizationMetrics as AgnoOptimizationMetrics
    from .agno import (
        PreflightAgnoModel,
        PreflightPostHook,
        PreflightPreHook,
        agno_available,
        create_preflight_hooks,
        get_model_name_from_agno,
    )
    from .agno import get_preflight_provider as get_agno_provider
    from .agno import optimize_messages as optimize_agno_messages

    _AGNO_AVAILABLE = True
except ImportError:
    _AGNO_AVAILABLE = False

# Re-export from crewai subpackage (optional dependency)
try:
    from .crewai import (
        PreflightToolWrapper as CrewAIToolWrapper,
    )
    from .crewai import (
        ToolCompressionMetrics as CrewAIToolCompressionMetrics,
    )
    from .crewai import (
        ToolMetricsCollector as CrewAIToolMetricsCollector,
    )
    from .crewai import (
        get_tool_metrics as get_crewai_tool_metrics,
    )
    from .crewai import (
        reset_tool_metrics as reset_crewai_tool_metrics,
    )
    from .crewai import (
        wrap_tools_with_preflight as wrap_crewai_tools,
    )

    _CREWAI_AVAILABLE = True
except ImportError:
    _CREWAI_AVAILABLE = False

# Re-export from autogen subpackage (optional dependency)
try:
    from .autogen import (
        PreflightToolWrapper as AutoGenToolWrapper,
    )
    from .autogen import (
        ToolCompressionMetrics as AutoGenToolCompressionMetrics,
    )
    from .autogen import (
        ToolMetricsCollector as AutoGenToolMetricsCollector,
    )
    from .autogen import (
        get_tool_metrics as get_autogen_tool_metrics,
    )
    from .autogen import (
        reset_tool_metrics as reset_autogen_tool_metrics,
    )
    from .autogen import (
        wrap_tools_with_preflight as wrap_autogen_tools,
    )

    _AUTOGEN_AVAILABLE = True
except ImportError:
    _AUTOGEN_AVAILABLE = False

__all__ = [
    # LangChain Core
    "PreflightChatModel",
    "PreflightCallbackHandler",
    "PreflightRunnable",
    "OptimizationMetrics",
    "optimize_messages",
    "langchain_available",
    # Provider Detection
    "detect_provider",
    "get_preflight_provider",
    "get_model_name_from_langchain",
    # Memory
    "PreflightChatMessageHistory",
    # Retrievers
    "PreflightDocumentCompressor",
    "CompressionMetrics",
    # Agents
    "PreflightToolWrapper",
    "ToolCompressionMetrics",
    "ToolMetricsCollector",
    "wrap_tools_with_preflight",
    "get_tool_metrics",
    "reset_tool_metrics",
    # LangSmith
    "PreflightLangSmithCallbackHandler",
    "is_langsmith_available",
    "is_langsmith_tracing_enabled",
    # Streaming
    "StreamingMetricsTracker",
    "StreamingMetricsCallback",
    "StreamingMetrics",
    "track_streaming_response",
    "track_async_streaming_response",
    # MCP
    "PreflightMCPCompressor",
    "PreflightMCPClientWrapper",
    "MCPCompressionResult",
    "MCPToolProfile",
    "compress_tool_result",
    "compress_tool_result_with_metrics",
    "create_preflight_mcp_proxy",
    "DEFAULT_MCP_PROFILES",
    # Agno
    "PreflightAgnoModel",
    "PreflightPreHook",
    "PreflightPostHook",
    "agno_available",
    "create_preflight_hooks",
    "get_agno_provider",
    "get_model_name_from_agno",
    "AgnoOptimizationMetrics",
    "optimize_agno_messages",
    # CrewAI
    "CrewAIToolWrapper",
    "CrewAIToolCompressionMetrics",
    "CrewAIToolMetricsCollector",
    "wrap_crewai_tools",
    "get_crewai_tool_metrics",
    "reset_crewai_tool_metrics",
    # AutoGen
    "AutoGenToolWrapper",
    "AutoGenToolCompressionMetrics",
    "AutoGenToolMetricsCollector",
    "wrap_autogen_tools",
    "get_autogen_tool_metrics",
    "reset_autogen_tool_metrics",
]
