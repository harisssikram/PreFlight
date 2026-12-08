"""Transform modules for Preflight SDK."""

from __future__ import annotations

import importlib.util
import warnings
from importlib import import_module
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # Expose concrete types to static analysis while keeping runtime imports lazy.
    from preflight.transforms.anchor_selector import (  # noqa: F401
        AnchorSelector,
        AnchorStrategy,
        AnchorWeights,
        DataPattern,
        calculate_information_score,
        compute_item_hash,
    )
    from preflight.transforms.base import Transform  # noqa: F401
    from preflight.transforms.cache_aligner import CacheAligner  # noqa: F401
    from preflight.transforms.code_compressor import (  # noqa: F401
        CodeAwareCompressor,
        CodeCompressionResult,
        CodeCompressorConfig,
        CodeLanguage,
        DocstringMode,
        detect_language,
        is_tree_sitter_available,
    )
    from preflight.transforms.content_detector import (  # noqa: F401
        ContentType,
        DetectionResult,
        detect_content_type,
    )
    from preflight.transforms.content_router import (  # noqa: F401
        CompressionStrategy,
        ContentRouter,
        ContentRouterConfig,
        RouterCompressionResult,
    )
    from preflight.transforms.diff_compressor import (  # noqa: F401
        DiffCompressionResult,
        DiffCompressor,
        DiffCompressorConfig,
    )
    from preflight.transforms.html_extractor import (  # noqa: F401
        HTMLExtractionResult,
        HTMLExtractor,
        HTMLExtractorConfig,
        is_html_content,
    )
    from preflight.transforms.log_compressor import (  # noqa: F401
        LogCompressionResult,
        LogCompressor,
        LogCompressorConfig,
    )
    from preflight.transforms.pipeline import TransformPipeline  # noqa: F401
    from preflight.transforms.search_compressor import (  # noqa: F401
        SearchCompressionResult,
        SearchCompressor,
        SearchCompressorConfig,
    )
    from preflight.transforms.smart_crusher import SmartCrusher, SmartCrusherConfig  # noqa: F401
    from preflight.transforms.tabular_ingest import (  # noqa: F401
        TabularCompressionResult,
        TabularCompressor,
        TabularCompressorConfig,
    )

_HTML_EXTRACTOR_AVAILABLE = importlib.util.find_spec("trafilatura") is not None

__all__ = [
    # Base
    "Transform",
    "TransformPipeline",
    # Anchor selection
    "AnchorSelector",
    "AnchorStrategy",
    "AnchorWeights",
    "DataPattern",
    "calculate_information_score",
    "compute_item_hash",
    # JSON compression
    "SmartCrusher",
    "SmartCrusherConfig",
    # Text compression (coding tasks)
    "ContentType",
    "DetectionResult",
    "detect_content_type",
    "SearchCompressor",
    "SearchCompressorConfig",
    "SearchCompressionResult",
    "LogCompressor",
    "LogCompressorConfig",
    "LogCompressionResult",
    "TabularCompressor",
    "TabularCompressorConfig",
    "TabularCompressionResult",
    "DiffCompressor",
    "DiffCompressorConfig",
    "DiffCompressionResult",
    # Code-aware compression (AST-based)
    "CodeAwareCompressor",
    "CodeCompressorConfig",
    "CodeCompressionResult",
    "CodeLanguage",
    "DocstringMode",
    "detect_language",
    "is_tree_sitter_available",
    # Content routing
    "ContentRouter",
    "ContentRouterConfig",
    "RouterCompressionResult",
    "CompressionStrategy",
    # Other transforms
    "CacheAligner",
    # HTML extraction (optional)
    "_HTML_EXTRACTOR_AVAILABLE",
]

# Conditionally add HTML extractor exports
if _HTML_EXTRACTOR_AVAILABLE:
    __all__.extend(
        [
            "HTMLExtractor",
            "HTMLExtractorConfig",
            "HTMLExtractionResult",
            "is_html_content",
        ]
    )

_LAZY_EXPORTS: dict[str, tuple[str, str]] = {
    # Base
    "Transform": ("preflight.transforms.base", "Transform"),
    "TransformPipeline": ("preflight.transforms.pipeline", "TransformPipeline"),
    # Anchor selection
    "AnchorSelector": ("preflight.transforms.anchor_selector", "AnchorSelector"),
    "AnchorStrategy": ("preflight.transforms.anchor_selector", "AnchorStrategy"),
    "AnchorWeights": ("preflight.transforms.anchor_selector", "AnchorWeights"),
    "DataPattern": ("preflight.transforms.anchor_selector", "DataPattern"),
    "calculate_information_score": (
        "preflight.transforms.anchor_selector",
        "calculate_information_score",
    ),
    "compute_item_hash": ("preflight.transforms.anchor_selector", "compute_item_hash"),
    # JSON compression
    "SmartCrusher": ("preflight.transforms.smart_crusher", "SmartCrusher"),
    "SmartCrusherConfig": ("preflight.transforms.smart_crusher", "SmartCrusherConfig"),
    # Text compression (coding tasks)
    "ContentType": ("preflight.transforms.content_detector", "ContentType"),
    "DetectionResult": ("preflight.transforms.content_detector", "DetectionResult"),
    "detect_content_type": ("preflight.transforms.content_detector", "detect_content_type"),
    "SearchCompressor": ("preflight.transforms.search_compressor", "SearchCompressor"),
    "SearchCompressorConfig": (
        "preflight.transforms.search_compressor",
        "SearchCompressorConfig",
    ),
    "SearchCompressionResult": (
        "preflight.transforms.search_compressor",
        "SearchCompressionResult",
    ),
    "LogCompressor": ("preflight.transforms.log_compressor", "LogCompressor"),
    "LogCompressorConfig": ("preflight.transforms.log_compressor", "LogCompressorConfig"),
    "LogCompressionResult": ("preflight.transforms.log_compressor", "LogCompressionResult"),
    "TabularCompressor": ("preflight.transforms.tabular_ingest", "TabularCompressor"),
    "TabularCompressorConfig": (
        "preflight.transforms.tabular_ingest",
        "TabularCompressorConfig",
    ),
    "TabularCompressionResult": (
        "preflight.transforms.tabular_ingest",
        "TabularCompressionResult",
    ),
    "DiffCompressor": ("preflight.transforms.diff_compressor", "DiffCompressor"),
    "DiffCompressorConfig": ("preflight.transforms.diff_compressor", "DiffCompressorConfig"),
    "DiffCompressionResult": (
        "preflight.transforms.diff_compressor",
        "DiffCompressionResult",
    ),
    # Code-aware compression (AST-based)
    "CodeAwareCompressor": ("preflight.transforms.code_compressor", "CodeAwareCompressor"),
    "CodeCompressorConfig": ("preflight.transforms.code_compressor", "CodeCompressorConfig"),
    "CodeCompressionResult": (
        "preflight.transforms.code_compressor",
        "CodeCompressionResult",
    ),
    "CodeLanguage": ("preflight.transforms.code_compressor", "CodeLanguage"),
    "DocstringMode": ("preflight.transforms.code_compressor", "DocstringMode"),
    "detect_language": ("preflight.transforms.code_compressor", "detect_language"),
    "is_tree_sitter_available": (
        "preflight.transforms.code_compressor",
        "is_tree_sitter_available",
    ),
    # Content routing
    "ContentRouter": ("preflight.transforms.content_router", "ContentRouter"),
    "ContentRouterConfig": ("preflight.transforms.content_router", "ContentRouterConfig"),
    "RouterCompressionResult": (
        "preflight.transforms.content_router",
        "RouterCompressionResult",
    ),
    "CompressionStrategy": ("preflight.transforms.content_router", "CompressionStrategy"),
    # Other transforms
    "CacheAligner": ("preflight.transforms.cache_aligner", "CacheAligner"),
    # HTML extraction (optional dependency - requires trafilatura)
    "HTMLExtractor": ("preflight.transforms.html_extractor", "HTMLExtractor"),
    "HTMLExtractorConfig": ("preflight.transforms.html_extractor", "HTMLExtractorConfig"),
    "HTMLExtractionResult": ("preflight.transforms.html_extractor", "HTMLExtractionResult"),
    "is_html_content": ("preflight.transforms.html_extractor", "is_html_content"),
}


# Lazy exports that are deprecated: accessing them warns at the caller.
_DEPRECATED_MODULES = frozenset({"preflight.transforms.anchor_selector"})


def __getattr__(name: str) -> object:
    if name == "__path__":
        raise AttributeError(name)
    if name == "_HTML_EXTRACTOR_AVAILABLE":
        return _HTML_EXTRACTOR_AVAILABLE

    try:
        module_name, attr_name = _LAZY_EXPORTS[name]
    except KeyError as exc:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from exc

    if module_name in _DEPRECATED_MODULES:
        warnings.warn(
            f"preflight.transforms.{name} is deprecated and will be removed in a future "
            "release; it has no replacement (SmartCrusher's anchor selection runs in Rust).",
            DeprecationWarning,
            stacklevel=2,
        )
        # Warn once, here, rather than again from the module's own import-time warning.
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            module = import_module(module_name)
        value = getattr(module, attr_name)
        # Cache it, so `from preflight.transforms import X` (which looks the
        # name up twice) warns once, and later accesses stay quiet.
        globals()[name] = value
        return value

    module = import_module(module_name)
    value = getattr(module, attr_name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
