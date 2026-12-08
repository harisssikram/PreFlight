"""Evaluation runners for different scenarios."""

from preflight.evals.runners.before_after import BeforeAfterRunner
from preflight.evals.runners.compression_only import CompressionOnlyRunner

__all__ = ["BeforeAfterRunner", "CompressionOnlyRunner"]
