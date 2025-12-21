"""Anthropic API client wrapper."""

from __future__ import annotations

import logging
import time
from typing import Any, AsyncIterator, Dict, Iterator, List, Optional

import anthropic
from anthropic import AsyncAnthropic

from src.config import get_settings
from src.core.models import CostEstimate, TokenUsage

logger = logging.getLogger(__name__)

# API timeout in seconds
API_TIMEOUT = 120.0


class AnthropicClient:
    """Wrapper around the Anthropic Python SDK."""

    def __init__(self, api_key: Optional[str] = None) -> None:
        """Initialize the Anthropic client.

        Args:
            api_key: Anthropic API key. If not provided, uses settings.
        """
        settings = get_settings()
        self._api_key = api_key or settings.anthropic_api_key

        if not self._api_key:
            raise ValueError(
                "Anthropic API key is required. "
                "Set ANTHROPIC_API_KEY environment variable or pass api_key parameter."
            )

        self._client = anthropic.Anthropic(api_key=self._api_key, timeout=API_TIMEOUT)
        self._async_client = AsyncAnthropic(api_key=self._api_key, timeout=API_TIMEOUT)

    def complete(
        self,
        prompt: str,
        model: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 1024,
        temperature: float = 1.0,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Execute a completion request.

        Args:
            prompt: User prompt
            model: Model identifier
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional parameters passed to API

        Returns:
            Dictionary containing response content, usage, and timing info
        """
        messages = [{"role": "user", "content": prompt}]

        start_time = time.perf_counter()

        response = self._client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt or "",
            messages=messages,
            **kwargs,
        )

        latency_ms = int((time.perf_counter() - start_time) * 1000)

        # Extract content
        content = ""
        if response.content:
            content = response.content[0].text if response.content[0].type == "text" else ""

        # Build usage
        usage = TokenUsage.from_counts(
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )

        # Calculate cost
        cost = CostEstimate.calculate(
            model=model,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )

        return {
            "content": content,
            "model": response.model,
            "usage": usage,
            "cost": cost,
            "latency_ms": latency_ms,
            "stop_reason": response.stop_reason,
            "id": response.id,
        }

    async def complete_async(
        self,
        prompt: str,
        model: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 1024,
        temperature: float = 1.0,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Execute an async completion request.

        Args:
            prompt: User prompt
            model: Model identifier
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional parameters passed to API

        Returns:
            Dictionary containing response content, usage, and timing info
        """
        messages = [{"role": "user", "content": prompt}]

        start_time = time.perf_counter()

        response = await self._async_client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt or "",
            messages=messages,
            **kwargs,
        )

        latency_ms = int((time.perf_counter() - start_time) * 1000)

        # Extract content
        content = ""
        if response.content:
            content = response.content[0].text if response.content[0].type == "text" else ""

        # Build usage
        usage = TokenUsage.from_counts(
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )

        # Calculate cost
        cost = CostEstimate.calculate(
            model=model,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )

        return {
            "content": content,
            "model": response.model,
            "usage": usage,
            "cost": cost,
            "latency_ms": latency_ms,
            "stop_reason": response.stop_reason,
            "id": response.id,
        }

    def stream(
        self,
        prompt: str,
        model: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 1024,
        temperature: float = 1.0,
        **kwargs: Any,
    ) -> Iterator[dict[str, Any]]:
        """Execute a streaming completion request.

        Args:
            prompt: User prompt
            model: Model identifier
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional parameters passed to API

        Yields:
            Dictionaries containing partial content and metadata
        """
        messages = [{"role": "user", "content": prompt}]

        start_time = time.perf_counter()
        first_token_time: Optional[float] = None

        with self._client.messages.stream(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt or "",
            messages=messages,
            **kwargs,
        ) as stream:
            for event in stream:
                if hasattr(event, "type"):
                    if event.type == "content_block_delta":
                        if first_token_time is None:
                            first_token_time = time.perf_counter()

                        yield {
                            "type": "delta",
                            "content": event.delta.text if hasattr(event.delta, "text") else "",
                        }
                    elif event.type == "message_stop":
                        latency_ms = int((time.perf_counter() - start_time) * 1000)
                        ttft_ms = (
                            int((first_token_time - start_time) * 1000)
                            if first_token_time
                            else None
                        )

                        # Get final message for usage
                        final_message = stream.get_final_message()

                        usage = TokenUsage.from_counts(
                            input_tokens=final_message.usage.input_tokens,
                            output_tokens=final_message.usage.output_tokens,
                        )

                        cost = CostEstimate.calculate(
                            model=model,
                            input_tokens=final_message.usage.input_tokens,
                            output_tokens=final_message.usage.output_tokens,
                        )

                        yield {
                            "type": "final",
                            "usage": usage,
                            "cost": cost,
                            "latency_ms": latency_ms,
                            "time_to_first_token_ms": ttft_ms,
                            "stop_reason": final_message.stop_reason,
                        }

    async def stream_async(
        self,
        prompt: str,
        model: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 1024,
        temperature: float = 1.0,
        **kwargs: Any,
    ) -> AsyncIterator[dict[str, Any]]:
        """Execute an async streaming completion request.

        Args:
            prompt: User prompt
            model: Model identifier
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional parameters passed to API

        Yields:
            Dictionaries containing partial content and metadata
        """
        messages = [{"role": "user", "content": prompt}]

        start_time = time.perf_counter()
        first_token_time: Optional[float] = None

        async with self._async_client.messages.stream(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt or "",
            messages=messages,
            **kwargs,
        ) as stream:
            async for event in stream:
                if hasattr(event, "type"):
                    if event.type == "content_block_delta":
                        if first_token_time is None:
                            first_token_time = time.perf_counter()

                        yield {
                            "type": "delta",
                            "content": event.delta.text if hasattr(event.delta, "text") else "",
                        }
                    elif event.type == "message_stop":
                        latency_ms = int((time.perf_counter() - start_time) * 1000)
                        ttft_ms = (
                            int((first_token_time - start_time) * 1000)
                            if first_token_time
                            else None
                        )

                        # Get final message for usage
                        final_message = await stream.get_final_message()

                        usage = TokenUsage.from_counts(
                            input_tokens=final_message.usage.input_tokens,
                            output_tokens=final_message.usage.output_tokens,
                        )

                        cost = CostEstimate.calculate(
                            model=model,
                            input_tokens=final_message.usage.input_tokens,
                            output_tokens=final_message.usage.output_tokens,
                        )

                        yield {
                            "type": "final",
                            "usage": usage,
                            "cost": cost,
                            "latency_ms": latency_ms,
                            "time_to_first_token_ms": ttft_ms,
                            "stop_reason": final_message.stop_reason,
                        }

    @staticmethod
    def count_tokens(text: str, model: str = "claude-sonnet-4-20250514") -> int:
        """Estimate token count for text.

        Uses tiktoken for estimation. Note that actual tokenization
        may differ slightly from Claude's tokenizer.

        Args:
            text: Text to count tokens for
            model: Model to estimate for (affects tokenizer choice)

        Returns:
            Estimated token count
        """
        try:
            import tiktoken

            # Use cl100k_base as approximation for Claude
            encoding = tiktoken.get_encoding("cl100k_base")
            return len(encoding.encode(text))
        except ImportError:
            # Fallback: rough estimate of 4 chars per token
            return len(text) // 4


# Singleton instance
_client: Optional[AnthropicClient] = None


def get_anthropic_client() -> AnthropicClient:
    """Get or create the Anthropic client singleton."""
    global _client
    if _client is None:
        _client = AnthropicClient()
    return _client
