"""Agno integration for Preflight SDK.

This module provides seamless integration with Agno (formerly Phidata),
enabling automatic context optimization for Agno agents.

Components:
1. PreflightAgnoModel - Wraps any Agno model to apply Preflight transforms
2. create_preflight_hooks - Creates pre/post hooks for Agno agents
3. optimize_messages - Standalone function for manual optimization

Example:
    from agno.agent import Agent
    from agno.models.openai import OpenAIChat
    from preflight.integrations.agno import PreflightAgnoModel

    # Wrap any Agno model
    model = OpenAIChat(id="gpt-4o")
    optimized_model = PreflightAgnoModel(model)

    # Use with agent
    agent = Agent(model=optimized_model)
    response = agent.run("Hello!")
"""

from .hooks import (
    HookMetrics,
    PreflightPostHook,
    PreflightPreHook,
    create_preflight_hooks,
)
from .model import (
    OptimizationMetrics,
    PreflightAgnoModel,
    agno_available,
    optimize_messages,
)
from .providers import get_model_name_from_agno, get_preflight_provider

__all__ = [
    # Model wrapper
    "PreflightAgnoModel",
    "OptimizationMetrics",
    "agno_available",
    "optimize_messages",
    # Hooks
    "create_preflight_hooks",
    "PreflightPreHook",
    "PreflightPostHook",
    "HookMetrics",
    # Provider detection
    "get_preflight_provider",
    "get_model_name_from_agno",
]
