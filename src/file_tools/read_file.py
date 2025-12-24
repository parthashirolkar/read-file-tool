"""Read file tool with pagination support, replicating deepagents/Claude Code functionality."""

from pathlib import Path

from langchain_core.tools import StructuredTool

MAX_LINE_LENGTH = 2000
LINE_NUMBER_WIDTH = 6
DEFAULT_READ_OFFSET = 0
DEFAULT_READ_LIMIT = 500
EMPTY_CONTENT_WARNING = "System reminder: File exists but has empty contents"


def format_content_with_line_numbers(
    content: str | list[str], start_line: int = 1
) -> str:
    """Format file content with line numbers (cat -n style).

    Chunks lines longer than MAX_LINE_LENGTH with continuation markers (e.g., 5.1, 5.2).

    Args:
        content: File content as string or list of lines
        start_line: Starting line number (default: 1)

    Returns:
        Formatted content with line numbers and continuation markers
    """
    if isinstance(content, str):
        lines = content.split("\n")
        if lines and lines[-1] == "":
            lines = lines[:-1]
    else:
        lines = content

    result_lines = []
    for i, line in enumerate(lines):
        line_num = i + start_line

        if len(line) <= MAX_LINE_LENGTH:
            result_lines.append(f"{line_num:{LINE_NUMBER_WIDTH}d}\t{line}")
        else:
            num_chunks = (len(line) + MAX_LINE_LENGTH - 1) // MAX_LINE_LENGTH
            for chunk_idx in range(num_chunks):
                start = chunk_idx * MAX_LINE_LENGTH
                end = min(start + MAX_LINE_LENGTH, len(line))
                chunk = line[start:end]
                if chunk_idx == 0:
                    result_lines.append(f"{line_num:{LINE_NUMBER_WIDTH}d}\t{chunk}")
                else:
                    continuation_marker = f"{line_num}.{chunk_idx}"
                    result_lines.append(
                        f"{continuation_marker:>{LINE_NUMBER_WIDTH}}\t{chunk}"
                    )

    return "\n".join(result_lines)


async def aread_file(
    file_path: str,
    offset: int = DEFAULT_READ_OFFSET,
    limit: int = DEFAULT_READ_LIMIT,
) -> str:
    """Read file content with line numbers.

    Args:
        file_path: Path to the file to read
        offset: Line number to start reading from (0-indexed). Default: 0
        limit: Maximum number of lines to read. Default: 500

    Returns:
        Formatted content with line numbers, or error message
    """
    path = Path(file_path)

    if not path.exists():
        return f"Error: File '{file_path}' not found"

    if not path.is_file():
        return f"Error: '{file_path}' is not a file"

    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return f"Error: Could not decode file '{file_path}' as UTF-8"

    if not content or content.strip() == "":
        return EMPTY_CONTENT_WARNING

    lines = content.splitlines()
    total_lines = len(lines)

    if offset >= total_lines:
        return f"Error: Line offset {offset} exceeds file length ({total_lines} lines)"

    start_idx = offset
    end_idx = min(start_idx + limit, total_lines)
    selected_lines = lines[start_idx:end_idx]

    return format_content_with_line_numbers(selected_lines, start_line=start_idx + 1)


def read_file(
    file_path: str,
    offset: int = DEFAULT_READ_OFFSET,
    limit: int = DEFAULT_READ_LIMIT,
) -> str:
    """Read file content with line numbers (synchronous wrapper)."""
    import asyncio

    return asyncio.run(aread_file(file_path, offset, limit))


TOOL_DESCRIPTION = """Reads a file from the filesystem. You can access any file directly by using this tool.
Assume this tool is able to read all files on the machine. If the User provides a path to a file assume that path is valid. It is okay to read a file that does not exist; an error will be returned.

Usage:
- The file_path parameter can be absolute or relative
- By default, it reads up to 500 lines starting from the beginning of the file
- **IMPORTANT for large files and codebase exploration**: Use pagination with offset and limit parameters to avoid context overflow
  - First scan: read_file(path, limit=100) to see file structure
  - Read more sections: read_file(path, offset=100, limit=200) for next 200 lines
  - Only omit limit (read full file) when necessary for editing
- Specify offset and limit: read_file(path, offset=0, limit=100) reads first 100 lines
- Any lines longer than 2000 characters will be truncated with continuation markers (e.g., 5.1, 5.2)
- Results are returned using cat -n format, with line numbers starting at 1
- If you read a file that exists but has empty contents you will receive a system reminder warning in place of file contents."""


read_file_tool = StructuredTool.from_function(
    name="read_file",
    description=TOOL_DESCRIPTION,
    func=read_file,
    coroutine=aread_file,
)
