"""Tools available to the agent."""

from tools.calculator import calculator_tool
from tools.file_reader import read_local_file_tool
from tools.web_search import web_search_tool

ALL_TOOLS = [web_search_tool, calculator_tool, read_local_file_tool]

__all__ = ["ALL_TOOLS", "web_search_tool", "calculator_tool", "read_local_file_tool"]
