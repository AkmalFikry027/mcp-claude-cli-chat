"""Application entry point for the MCP Claude command-line chatbot."""

import asyncio  # Provides the asynchronous event loop used by the application.
import sys  # Reads optional MCP server script paths from command-line arguments.
import os  # Reads configuration values from environment variables.
from dotenv import load_dotenv  # Loads variables from the local .env file.
from contextlib import AsyncExitStack  # Cleans up all asynchronous connections safely.

from mcp_client import MCPClient  # Wraps communication with MCP servers.
from core.claude import Claude  # Provides access to the Anthropic Claude API.

from core.cli_chat import CliChat  # Connects chat behavior to document features.
from core.cli import CliApp  # Provides the interactive terminal interface.

# Load environment variables from .env before reading the application settings.
load_dotenv()

# Read the Claude model name and Anthropic API key from the environment.
claude_model = os.getenv("CLAUDE_MODEL", "")
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY", "")

# Stop immediately with a useful message if the required settings are missing.
assert claude_model, "Error: CLAUDE_MODEL cannot be empty. Update .env"
assert anthropic_api_key, (
    "Error: ANTHROPIC_API_KEY cannot be empty. Update .env"
)


async def main():
    """Create the services and run the interactive chatbot."""

    # Create the Claude service using the model configured in the environment.
    claude_service = Claude(model=claude_model)

    # Any script paths passed after main.py are treated as additional MCP servers.
    server_scripts = sys.argv[1:]
    clients = {}

    # Select the command used to start the built-in document MCP server.
    # USE_UV=1 starts it through uv; otherwise, the regular Python interpreter is used.
    command, args = (
        ("uv", ["run", "mcp_server.py"])
        if os.getenv("USE_UV", "0") == "1"
        else ("python", ["mcp_server.py"])
    )

    # AsyncExitStack ensures every MCP connection is closed when the application exits.
    async with AsyncExitStack() as stack:
        # Start and connect to the built-in document MCP server.
        doc_client = await stack.enter_async_context(
            MCPClient(command=command, args=args)
        )
        clients["doc_client"] = doc_client

        # Start any additional MCP servers supplied on the command line.
        for i, server_script in enumerate(server_scripts):
            client_id = f"client_{i}_{server_script}"
            client = await stack.enter_async_context(
                MCPClient(command="uv", args=["run", server_script])
            )
            clients[client_id] = client

        # Combine Claude, the MCP clients, and document support into the chat agent.
        chat = CliChat(
            doc_client=doc_client,
            clients=clients,
            claude_service=claude_service,
        )

        # Create the terminal application and load its resources and prompts.
        cli = CliApp(chat)
        await cli.initialize()

        # Start accepting user input until the user interrupts the application.
        await cli.run()


if __name__ == "__main__":
    # Windows needs the Proactor event loop for some asynchronous subprocess operations.
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    # Start the asynchronous application entry point.
    asyncio.run(main())
