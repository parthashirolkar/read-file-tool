# read-file-tool

LangChain tool for reading files with pagination, replicating deepagents/Claude Code functionality.

## Features

- Pagination with `offset` and `limit` parameters to avoid context overflow
- Line numbers in `cat -n` format for easy reference
- Continuation markers for lines >2000 chars (e.g., 5.1, 5.2)
- Both sync (`read_file`) and async (`aread_file`) support
- Structured error messages (file not found, permission errors, encoding errors)
- UTF-8 encoding with fallback handling

## Installation

```bash
uv sync
```

## Usage

### With LangChain `create_agent` (Recommended)

```python
import asyncio
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from file_tools import read_file_tool

async def main():
    model = ChatOllama(model="qwen2.5:3b", num_ctx=8000)
    tools = [read_file_tool]

    agent = create_agent(
        model,
        tools,
        system_prompt="You are a helpful assistant with access to a read_file tool."
    )

    result = await agent.ainvoke({
        "messages": [
            HumanMessage(content="Read lines 0-100 of /path/to/file.py")
        ]
    })
    print(result["messages"][-1].content)

asyncio.run(main())
```

### Direct Function Usage

```python
from file_tools import read_file

# Read first 500 lines (default)
content = read_file("/path/to/file.py")

# Read with pagination
content = read_file("/path/to/file.py", offset=100, limit=200)
```

### Tool Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `file_path` | str | required | Absolute or relative path to file |
| `offset` | int | 0 | Line number to start from (0-indexed) |
| `limit` | int | 500 | Maximum number of lines to read |

## Development

```bash
uv run python examples/test_tool.py
```
