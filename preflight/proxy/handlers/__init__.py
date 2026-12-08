"""Handler mixins for PreflightProxy.

Each mixin class contains methods extracted from PreflightProxy that handle
requests for a specific provider or concern. The mixins rely on PreflightProxy's
__init__ for all self.* attributes (duck typing).
"""

from preflight.proxy.handlers.anthropic import AnthropicHandlerMixin
from preflight.proxy.handlers.batch import BatchHandlerMixin
from preflight.proxy.handlers.bedrock import BedrockHandlerMixin
from preflight.proxy.handlers.gemini import GeminiHandlerMixin
from preflight.proxy.handlers.openai import OpenAIHandlerMixin
from preflight.proxy.handlers.streaming import StreamingMixin

__all__ = [
    "AnthropicHandlerMixin",
    "BatchHandlerMixin",
    "BedrockHandlerMixin",
    "GeminiHandlerMixin",
    "OpenAIHandlerMixin",
    "StreamingMixin",
]
