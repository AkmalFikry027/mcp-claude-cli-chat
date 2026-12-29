"""Async wrapper around the Anthropic Claude API."""

import asyncio
from typing import Any

from anthropic import Anthropic
from anthropic.types import Message


class Claude:
    def __init__(self, model: str):
        self.client = Anthropic()
        self.model = model

    def add_user_message(self, messages: list, message: Any) -> None:
        user_message = {
            "role": "user",
            "content": message.content
            if isinstance(message, Message)
            else message,
        }
        messages.append(user_message)

    def add_assistant_message(self, messages: list, message: Any) -> None:
        assistant_message = {
            "role": "assistant",
            "content": message.content
            if isinstance(message, Message)
            else message,
        }
        messages.append(assistant_message)

    def text_from_message(self, message: Message) -> str:
        return "\n".join(
            [block.text for block in message.content if block.type == "text"]
        )

    def _create_message(self, params: dict[str, Any]) -> Message:
        """Call the synchronous SDK client from a worker thread."""
        return self.client.messages.create(**params)

    async def chat(
        self,
        messages: list,
        system: str | None = None,
        temperature: float = 1.0,
        stop_sequences: list[str] | None = None,
        tools: list[dict[str, Any]] | None = None,
        thinking: bool = False,
        thinking_budget: int = 1024,
    ) -> Message:
        """Send a request without blocking the asyncio event loop."""
        params: dict[str, Any] = {
            "model": self.model,
            "max_tokens": 8000,
            "messages": messages,
            "temperature": temperature,
        }

        if stop_sequences is not None:
            params["stop_sequences"] = stop_sequences

        if thinking:
            params["thinking"] = {
                "type": "enabled",
                "budget_tokens": thinking_budget,
            }

        if tools:
            params["tools"] = tools

        if system:
            params["system"] = system

        # The Anthropic sync client performs network I/O. Run it in a worker
        # thread so the interactive CLI and MCP subprocesses remain responsive.
        message = await asyncio.to_thread(self._create_message, params)
        return message
