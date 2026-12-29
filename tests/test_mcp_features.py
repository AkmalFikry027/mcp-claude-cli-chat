"""Tests for document resources, MCP integration, and CLI commands."""

import sys
import unittest
from pathlib import Path
from typing import cast

from mcp.types import PromptMessage, TextContent

from core.claude import Claude
from core.cli_chat import CliChat
from mcp_client import MCPClient


class FakeDocumentClient:
    """Small in-memory client used to test CliChat without Claude or a process."""

    def __init__(self):
        self.documents = {
            "report.pdf": "The condenser tower is operating normally.",
            "plan.md": "The implementation has three phases.",
        }
        self.prompt_calls = []

    async def list_prompts(self):
        return []

    async def read_resource(self, uri):
        if uri == "docs://documents":
            return list(self.documents)
        return self.documents[uri.rsplit("/", 1)[-1]]

    async def get_prompt(self, name, arguments):
        self.prompt_calls.append((name, arguments))
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text=f"Process {arguments['doc_id']} with {name}.",
                ),
            )
        ]


class CliChatTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.client = FakeDocumentClient()
        self.chat = CliChat(
            doc_client=self.client,
            clients={},
            claude_service=cast(Claude, object()),
        )

    async def test_document_mention_adds_document_context(self):
        await self.chat._process_query("What is in @report.pdf?")

        message = self.chat.messages[-1]["content"]
        self.assertIn('<document id="report.pdf">', message)
        self.assertIn("The condenser tower is operating normally.", message)

    async def test_slash_command_fetches_prompt(self):
        await self.chat._process_query("/summarize report.pdf")

        self.assertEqual(
            self.client.prompt_calls,
            [("summarize", {"doc_id": "report.pdf"})],
        )
        self.assertEqual(
            self.chat.messages[-1]["content"],
            "Process report.pdf with summarize.",
        )

    async def test_slash_command_requires_a_document_id(self):
        with self.assertRaises(ValueError):
            await self.chat._process_query("/summarize")


class MCPIntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def test_document_server_exposes_tools_resources_and_prompts(self):
        server_path = Path(__file__).parents[1] / "mcp_server.py"

        async with MCPClient(
            command=sys.executable,
            args=[str(server_path)],
        ) as client:
            tools = {tool.name for tool in await client.list_tools()}
            prompts = {prompt.name for prompt in await client.list_prompts()}
            document_ids = await client.read_resource("docs://documents")
            document = await client.read_resource("docs://documents/report.pdf")
            tool_result = await client.call_tool(
                "read_document", {"doc_id": "report.pdf"}
            )
            prompt_messages = await client.get_prompt(
                "summarize", {"doc_id": "report.pdf"}
            )

        self.assertEqual(tools, {"read_document", "edit_document"})
        self.assertEqual(prompts, {"format", "summarize"})
        self.assertIn("report.pdf", document_ids)
        self.assertIn("condenser tower", document)
        self.assertEqual(tool_result.content[0].text, document)
        self.assertIn("report.pdf", prompt_messages[0].content.text)


if __name__ == "__main__":
    unittest.main()
