"""Tool 3: read local .txt / .md files, restricted to the project's data/ folder.

SECURITY: the requested path is resolved to an absolute path and must stay
INSIDE data/. This blocks directory traversal ("../.env", "/etc/passwd", ...).
"""

from langchain_core.tools import tool

import config


class FileAccessError(Exception):
    """Raised when a file cannot be read safely."""


def _list_available_files() -> list[str]:
    root = config.DATA_DIR.resolve()
    if not root.exists():
        return []
    return sorted(
        str(p.relative_to(root))
        for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in config.ALLOWED_EXTENSIONS
    )


def read_file_safely(filename: str) -> tuple[str, str]:
    """Return (relative_name, contents). Raises FileAccessError if not allowed."""
    name = (filename or "").strip().strip("\"'")
    if not name:
        raise FileAccessError("No filename was provided.")

    data_root = config.DATA_DIR.resolve()
    candidate = (data_root / name).resolve()

    # Directory traversal guard: the final path must live inside data/.
    if not candidate.is_relative_to(data_root):
        raise FileAccessError("Access denied: only files inside the data/ folder can be read.")

    if candidate.suffix.lower() not in config.ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(config.ALLOWED_EXTENSIONS))
        raise FileAccessError(f"Unsupported file type. Allowed types: {allowed}")

    if not candidate.is_file():
        available = ", ".join(_list_available_files()) or "none"
        raise FileAccessError(f"File '{name}' not found. Available files: {available}")

    try:
        text = candidate.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise FileAccessError(f"Could not read the file: {exc}")

    if len(text) > config.MAX_FILE_CHARS:
        text = text[: config.MAX_FILE_CHARS] + "\n...[file truncated]"
    return str(candidate.relative_to(data_root)), text


@tool("read_local_file")
def read_local_file_tool(filename: str) -> str:
    """Read a local .txt or .md file from the project's data folder.

    Input is just the file name, for example "research.txt". Use this when the
    user mentions a local file, their notes, or their own research.
    """
    try:
        rel_name, text = read_file_safely(filename)
        return f"File: {rel_name} ({len(text)} characters)\n\n{text}"
    except FileAccessError as exc:
        return f"Error: {exc}"
