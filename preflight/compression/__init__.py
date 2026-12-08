"""Universal compression with ML-based content detection.

.. deprecated::
    The package API (``compress``, ``UniversalCompressor``,
    ``UniversalCompressorConfig``, ``CompressionResult``, ``MagikaDetector``,
    ``ContentType``, ``StructureMask``) is unused inside Preflight and will be
    removed in a future release. Use ``preflight.compress()`` for one-call
    compression, or ``ContentRouter`` from ``preflight.transforms``.

``preflight.compression.detector`` is still used by the proxy (Magika preload
at startup) and importing it does not warn.
"""

from __future__ import annotations

import warnings
from importlib import import_module
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from preflight.compression.detector import ContentType, MagikaDetector
    from preflight.compression.masks import StructureMask
    from preflight.compression.universal import (
        CompressionResult,
        UniversalCompressor,
        UniversalCompressorConfig,
        compress,
    )

__all__ = [
    # Simple API
    "compress",
    # Full API
    "UniversalCompressor",
    "UniversalCompressorConfig",
    "CompressionResult",
    # Advanced
    "MagikaDetector",
    "ContentType",
    "StructureMask",
]

_DEPRECATED_EXPORTS: dict[str, tuple[str, str]] = {
    "compress": ("preflight.compression.universal", "compress"),
    "UniversalCompressor": ("preflight.compression.universal", "UniversalCompressor"),
    "UniversalCompressorConfig": ("preflight.compression.universal", "UniversalCompressorConfig"),
    "CompressionResult": ("preflight.compression.universal", "CompressionResult"),
    "MagikaDetector": ("preflight.compression.detector", "MagikaDetector"),
    "ContentType": ("preflight.compression.detector", "ContentType"),
    "StructureMask": ("preflight.compression.masks", "StructureMask"),
}

# On importlib.reload() the module dict is reused; drop cached exports so the
# next access resolves (and warns) against the current submodules.
for _name in _DEPRECATED_EXPORTS:
    globals().pop(_name, None)
del _name


def __getattr__(name: str) -> object:
    try:
        module_name, attr_name = _DEPRECATED_EXPORTS[name]
    except KeyError as exc:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from exc
    warnings.warn(
        f"preflight.compression.{name} is deprecated and will be removed in a future release; "
        "use preflight.compress() for one-call compression, or ContentRouter from preflight.transforms.",
        DeprecationWarning,
        stacklevel=2,
    )
    # Warn once, here, rather than again from universal.py's import-time warning.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        module = import_module(module_name)
    value = getattr(module, attr_name)
    # Cache it, so `from preflight.compression import X` (which looks the name
    # up twice) warns once, and later accesses stay quiet.
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
