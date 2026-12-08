"""Model registry and shared ML model helpers.

Provides a centralized registry of LLM models with their capabilities,
context limits, pricing, and provider information.

Also exposes ML model helpers for sharing heavy model instances
(sentence transformers, SIGLIP, spaCy) so the same model is not loaded
multiple times across the process.
"""

from __future__ import annotations

from importlib import import_module

__all__ = [
    # LLM Registry
    "ModelRegistry",
    "ModelInfo",
    "get_model_info",
    "list_models",
    "register_model",
    # ML Model Registry
    "MLModelRegistry",
    "get_sentence_transformer",
    "get_siglip",
    "get_spacy",
]

# Keep the package entrypoint lightweight so importing preflight.models does
# not eagerly load optional ML dependencies until a specific export is used.
_LAZY_EXPORTS: dict[str, tuple[str, str]] = {
    # LLM registry
    "ModelRegistry": ("preflight.models.registry", "ModelRegistry"),
    "ModelInfo": ("preflight.models.registry", "ModelInfo"),
    "get_model_info": ("preflight.models.registry", "get_model_info"),
    "list_models": ("preflight.models.registry", "list_models"),
    "register_model": ("preflight.models.registry", "register_model"),
    # ML model registry
    "MLModelRegistry": ("preflight.models.ml_models", "MLModelRegistry"),
    "get_sentence_transformer": ("preflight.models.ml_models", "get_sentence_transformer"),
    "get_siglip": ("preflight.models.ml_models", "get_siglip"),
    "get_spacy": ("preflight.models.ml_models", "get_spacy"),
}


def __getattr__(name: str) -> object:
    """Resolve model exports lazily while preserving package imports."""
    if name == "__path__":
        raise AttributeError(name)

    try:
        module_name, attr_name = _LAZY_EXPORTS[name]
    except KeyError as exc:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from exc

    module = import_module(module_name)
    value = getattr(module, attr_name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
