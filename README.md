# MCP Chat

MCP Chat is a command-line interface application that enables interactive chat capabilities with AI models through the Anthropic API. The application supports document retrieval, command-based prompts, and extensible tool integrations via the MCP (Model Context Protocol) architecture.

## Prerequisites

- Python 3.10 to 3.13
- Anthropic API Key
- A Claude model name
- uv (recommended)

## Setup

### Step 1: Configure the environment variables

1. Copy `.env.example` to `.env` in the project root.
2. Update the values in `.env`:

```env
CLAUDE_MODEL=claude-3-5-sonnet-latest
ANTHROPIC_API_KEY=your-anthropic-api-key
USE_UV=1
```

### Step 2: Install dependencies

#### Option 1: Setup with uv (Recommended)

[uv](https://github.com/astral-sh/uv) is a fast Python package installer and resolver.

1. Install uv, if not already installed:

```bash
pip install uv
```

2. Create and activate a virtual environment if you want one explicitly:

```bash
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install the project and its dependencies:

```bash
uv pip install -e .
```

4. Run the project:

```bash
uv run main.py
```

#### Option 2: Setup without uv

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies and set `USE_UV=0` in the `.env` file:

```bash
pip install "anthropic<1" python-dotenv prompt-toolkit "mcp[cli]>=1.8.0,<2" "certifi==2026.10.18"
```

3. Run the project

```bash
python main.py
```

## Usage

### Basic Interaction

Simply type your message and press Enter to chat with the model.

### Document Retrieval

Use the @ symbol followed by a document ID to include document content in your query:

```
> Tell me about @deposition.md
```

### Commands

Use the / prefix to execute commands defined in the MCP server:

```
> /format deposition.md
```

Commands will auto-complete when you press Tab.

## Development

### Adding New Documents

Place `.md`, `.txt`, `.pdf`, or `.docx` files in the `documents/` folder. The MCP
server loads them automatically when it starts. The original sample documents
remain available when the folder is empty.

Document edits made through the MCP tool currently remain in memory and are not
written back to the source file.

Keep your `.env` file private. It contains your Anthropic API key and is excluded
from Git by `.gitignore`.

### MCP Features

The project currently includes:

- MCP tool discovery and execution
- Document listing and document-content resources
- Document reading and editing tools
- `format` and `summarize` MCP prompts
- `@document` context extraction in the CLI
- `/format document` and `/summarize document` commands

### Tests

Run the unit and MCP integration tests with:

```bash
uv run python -m unittest discover -s tests -v
```
