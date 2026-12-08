"""
Preflight - The Context Optimization Layer for LLM Applications.

Cut your LLM costs by 50-90% without losing accuracy.

Preflight wraps LLM clients to provide:
- Smart compression of tool outputs (keeps errors, anomalies, relevant items)
- Cache-aligned prefix optimization for better provider cache hits
- Rolling window token management for long conversations
- Full streaming support with zero accuracy loss

Quick Start:

    from preflight import PreflightClient, OpenAIProvider
    from openai import OpenAI

    # Wrap your existing client
    client = PreflightClient(
        original_client=OpenAI(),
        provider=OpenAIProvider(),
        default_mode="optimize",
    )

    # Use exactly like the original client
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "user", "content": "Hello!"},
        ],
    )

    # Check savings
    stats = client.get_stats()
    print(f"Tokens saved: {stats['session']['tokens_saved_total']}")

Verify It's Working:

    # Validate configuration
    result = client.validate_setup()
    if not result["valid"]:
        print("Issues:", result)

    # Enable logging to see what's happening
    import logging
    logging.basicConfig(level=logging.INFO)
    # INFO:preflight.transforms.pipeline:Pipeline complete: 45000 -> 4500 tokens

Simulate Before Sending:

    plan = client.chat.completions.simulate(
        model="gpt-4o",
        messages=large_messages,
    )
    print(f"Would save {plan.tokens_saved} tokens")
    print(f"Transforms: {plan.transforms}")

Error Handling:

    from preflight import PreflightError, ConfigurationError, ProviderError

    try:
        response = client.chat.completions.create(...)
    except ConfigurationError as e:
        print(f"Config issue: {e.details}")
    except PreflightError as e:
        print(f"Preflight error: {e}")

For more examples, see the examples/ directory in the Preflight checkout.
"""

from __future__ import annotations

from importlib import import_module
from typing import Any

from ._ort import disable_ort_telemetry_by_default, ensure_ort_dylib_pinned
from ._version import __version__  # noqa: F401
from .offline import pin_litellm_cost_map_local

# Must run before any ONNX Runtime initializes (Python package or the Rust
# core's dylib): ORT reads ORT_DISABLE_TELEMETRY once, at startup, and
# otherwise uploads usage telemetry to Microsoft. See `preflight/_ort.py`.
disable_ort_telemetry_by_default()

# Must run before anything can import `preflight._core`: on Windows the
# Rust core resolves onnxruntime.dll at runtime (ort load-dynamic), and
# the bare DLL search lands on the Windows ML System32 build, which
# deadlocks ort session init (Win11 24H2+). Windows-gated, idempotent,
# ~microseconds. See `preflight/_ort.py` for the full story.
ensure_ort_dylib_pinned()

# Under PREFLIGHT_OFFLINE, litellm must not fetch its pricing table from GitHub
# at import time. Each litellm import in this package pins that itself; this
# call also covers a host that imports litellm after Preflight. A no-op unless
# the switch is set. See `preflight/offline.py`.
pin_litellm_cost_map_local()

from .compress import (  # noqa: E402
    CompressConfig,
    CompressResult,
    compress,
    compress_spreadsheet,
    densify,
)

# Keep a real callable bound for the one-function compression API so
# `from preflight import compress` is never shadowed by the submodule object.

__all__ = [
    # Main client
    "PreflightClient",
    # Providers
    "Provider",
    "TokenCounter",
    "OpenAIProvider",
    "AnthropicProvider",
    # Exceptions
    "PreflightError",
    "ConfigurationError",
    "ProviderError",
    "StorageError",
    "CompressionError",
    "TokenizationError",
    "CacheError",
    "ValidationError",
    "TransformError",
    # Config
    "PreflightConfig",
    "PreflightMode",
    "SmartCrusherConfig",
    "CacheAlignerConfig",
    "CacheOptimizerConfig",
    "RelevanceScorerConfig",
    # Data models
    "Block",
    "CachePrefixMetrics",
    "DiffArtifact",
    "RequestMetrics",
    "SimulationResult",
    "MessageDecision",
    "TransformDiff",
    "TransformResult",
    "WasteSignals",
    # Transforms
    "SmartCrusher",
    "CacheAligner",
    "TransformPipeline",
    # Cache optimizers
    "BaseCacheOptimizer",
    "CacheConfig",
    "CacheMetrics",
    "CacheResult",
    "CacheStrategy",
    "OptimizationContext",
    "CacheOptimizerRegistry",
    "AnthropicCacheOptimizer",
    "OpenAICacheOptimizer",
    "GoogleCacheOptimizer",
    "SemanticCache",
    "SemanticCacheLayer",
    # Relevance scoring - BM25 always available, embeddings require sentence-transformers
    "RelevanceScore",
    "RelevanceScorer",
    "BM25Scorer",
    "EmbeddingScorer",
    "HybridScorer",
    "create_scorer",
    "embedding_available",
    # Utilities
    "Tokenizer",
    "count_tokens_text",
    "count_tokens_messages",
    "generate_report",
    # Observability
    "PreflightOtelMetrics",
    "PreflightTracer",
    "LangfuseTracingConfig",
    "OTelMetricsConfig",
    "configure_otel_metrics",
    "configure_langfuse_tracing",
    "get_preflight_tracer",
    "get_langfuse_tracing_status",
    "get_otel_metrics",
    "get_otel_metrics_status",
    "reset_preflight_tracing",
    "reset_otel_metrics",
    # Memory - optional hierarchical memory system
    "with_memory",  # Main user-facing API
    "Memory",
    "ScopeLevel",
    "HierarchicalMemory",
    "MemoryConfig",
    "EmbedderBackend",
    # One-function compression API
    "compress",
    "densify",
    "compress_spreadsheet",
    "CompressConfig",
    "CompressResult",
    # Reverse densified tool output (for consumers of mode="agent" output)
    "expand_compacted",
    "is_compacted",
    # Hooks
    "CompressionHooks",
    "CompressContext",
    "CompressEvent",
    # Canonical pipeline
    "PipelineStage",
    "PipelineEvent",
    "PipelineExtensionManager",
    "CANONICAL_PIPELINE_STAGES",
    # Shared context for multi-agent workflows
    "SharedContext",
]

# Keep package-level imports lightweight so `import preflight` does not eagerly
# load provider SDKs, ML stacks, or optional proxy/runtime integrations.
_LAZY_EXPORTS: dict[str, tuple[str, str]] = {
    # Main client
    "PreflightClient": ("preflight.client", "PreflightClient"),
    # Providers
    "Provider": ("preflight.providers", "Provider"),
    "TokenCounter": ("preflight.providers", "TokenCounter"),
    "OpenAIProvider": ("preflight.providers", "OpenAIProvider"),
    "AnthropicProvider": ("preflight.providers", "AnthropicProvider"),
    # Exceptions
    "PreflightError": ("preflight.exceptions", "PreflightError"),
    "ConfigurationError": ("preflight.exceptions", "ConfigurationError"),
    "ProviderError": ("preflight.exceptions", "ProviderError"),
    "StorageError": ("preflight.exceptions", "StorageError"),
    "CompressionError": ("preflight.exceptions", "CompressionError"),
    "TokenizationError": ("preflight.exceptions", "TokenizationError"),
    "CacheError": ("preflight.exceptions", "CacheError"),
    "ValidationError": ("preflight.exceptions", "ValidationError"),
    "TransformError": ("preflight.exceptions", "TransformError"),
    # Config
    "PreflightConfig": ("preflight.config", "PreflightConfig"),
    "PreflightMode": ("preflight.config", "PreflightMode"),
    "SmartCrusherConfig": ("preflight.config", "SmartCrusherConfig"),
    "CacheAlignerConfig": ("preflight.config", "CacheAlignerConfig"),
    "CacheOptimizerConfig": ("preflight.config", "CacheOptimizerConfig"),
    "RelevanceScorerConfig": ("preflight.config", "RelevanceScorerConfig"),
    # Data models
    "Block": ("preflight.config", "Block"),
    "CachePrefixMetrics": ("preflight.config", "CachePrefixMetrics"),
    "DiffArtifact": ("preflight.config", "DiffArtifact"),
    "RequestMetrics": ("preflight.config", "RequestMetrics"),
    "SimulationResult": ("preflight.config", "SimulationResult"),
    "MessageDecision": ("preflight.config", "MessageDecision"),
    "TransformDiff": ("preflight.config", "TransformDiff"),
    "TransformResult": ("preflight.config", "TransformResult"),
    "WasteSignals": ("preflight.config", "WasteSignals"),
    # Transforms
    "SmartCrusher": ("preflight.transforms", "SmartCrusher"),
    "CacheAligner": ("preflight.transforms", "CacheAligner"),
    "TransformPipeline": ("preflight.transforms", "TransformPipeline"),
    # Cache optimizers
    "BaseCacheOptimizer": ("preflight.cache", "BaseCacheOptimizer"),
    "CacheConfig": ("preflight.cache", "CacheConfig"),
    "CacheMetrics": ("preflight.cache", "CacheMetrics"),
    "CacheResult": ("preflight.cache", "CacheResult"),
    "CacheStrategy": ("preflight.cache", "CacheStrategy"),
    "OptimizationContext": ("preflight.cache", "OptimizationContext"),
    "CacheOptimizerRegistry": ("preflight.cache", "CacheOptimizerRegistry"),
    "AnthropicCacheOptimizer": ("preflight.cache", "AnthropicCacheOptimizer"),
    "OpenAICacheOptimizer": ("preflight.cache", "OpenAICacheOptimizer"),
    "GoogleCacheOptimizer": ("preflight.cache", "GoogleCacheOptimizer"),
    "SemanticCache": ("preflight.cache", "SemanticCache"),
    "SemanticCacheLayer": ("preflight.cache", "SemanticCacheLayer"),
    # Relevance scoring
    "RelevanceScore": ("preflight.relevance", "RelevanceScore"),
    "RelevanceScorer": ("preflight.relevance", "RelevanceScorer"),
    "BM25Scorer": ("preflight.relevance", "BM25Scorer"),
    "EmbeddingScorer": ("preflight.relevance", "EmbeddingScorer"),
    "HybridScorer": ("preflight.relevance", "HybridScorer"),
    "create_scorer": ("preflight.relevance", "create_scorer"),
    "embedding_available": ("preflight.relevance", "embedding_available"),
    # Utilities
    "Tokenizer": ("preflight.tokenizer", "Tokenizer"),
    "count_tokens_text": ("preflight.tokenizer", "count_tokens_text"),
    "count_tokens_messages": ("preflight.tokenizer", "count_tokens_messages"),
    "generate_report": ("preflight.reporting", "generate_report"),
    # Observability
    "PreflightOtelMetrics": ("preflight.observability", "PreflightOtelMetrics"),
    "PreflightTracer": ("preflight.observability", "PreflightTracer"),
    "LangfuseTracingConfig": ("preflight.observability", "LangfuseTracingConfig"),
    "OTelMetricsConfig": ("preflight.observability", "OTelMetricsConfig"),
    "configure_otel_metrics": ("preflight.observability", "configure_otel_metrics"),
    "configure_langfuse_tracing": ("preflight.observability", "configure_langfuse_tracing"),
    "get_preflight_tracer": ("preflight.observability", "get_preflight_tracer"),
    "get_langfuse_tracing_status": ("preflight.observability", "get_langfuse_tracing_status"),
    "get_otel_metrics": ("preflight.observability", "get_otel_metrics"),
    "get_otel_metrics_status": ("preflight.observability", "get_otel_metrics_status"),
    "reset_preflight_tracing": ("preflight.observability", "reset_preflight_tracing"),
    "reset_otel_metrics": ("preflight.observability", "reset_otel_metrics"),
    # One-function API
    "compress": ("preflight.compress", "compress"),
    "densify": ("preflight.compress", "densify"),
    "compress_spreadsheet": ("preflight.compress", "compress_spreadsheet"),
    "expand_compacted": ("preflight.transforms.compaction_codec", "expand_compacted"),
    "is_compacted": ("preflight.transforms.compaction_codec", "is_compacted"),
    # Hooks
    "CompressionHooks": ("preflight.hooks", "CompressionHooks"),
    "CompressContext": ("preflight.hooks", "CompressContext"),
    "CompressEvent": ("preflight.hooks", "CompressEvent"),
    # Canonical pipeline
    "PipelineStage": ("preflight.pipeline", "PipelineStage"),
    "PipelineEvent": ("preflight.pipeline", "PipelineEvent"),
    "PipelineExtensionManager": ("preflight.pipeline", "PipelineExtensionManager"),
    "CANONICAL_PIPELINE_STAGES": ("preflight.pipeline", "CANONICAL_PIPELINE_STAGES"),
    # Shared context
    "SharedContext": ("preflight.shared_context", "SharedContext"),
}

# Memory remains optional and preserves the long-standing behavior of exposing
# `None` when the extra dependencies are not installed.
_OPTIONAL_EXPORTS = {
    "with_memory": ("preflight.memory", "with_memory"),
    "Memory": ("preflight.memory", "Memory"),
    "ScopeLevel": ("preflight.memory", "ScopeLevel"),
    "HierarchicalMemory": ("preflight.memory", "HierarchicalMemory"),
    "MemoryConfig": ("preflight.memory", "MemoryConfig"),
    "EmbedderBackend": ("preflight.memory", "EmbedderBackend"),
}


def __getattr__(name: str) -> Any:
    """Resolve package exports lazily while preserving legacy import paths."""
    module_attr = _LAZY_EXPORTS.get(name)
    if module_attr is not None:
        module_name, attr_name = module_attr
        value = getattr(import_module(module_name), attr_name)
        globals()[name] = value
        return value

    optional_module_attr = _OPTIONAL_EXPORTS.get(name)
    if optional_module_attr is not None:
        module_name, attr_name = optional_module_attr
        try:
            value = getattr(import_module(module_name), attr_name)
        except ImportError:
            value = None
        globals()[name] = value
        return value

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
