"""Agent construction and execution with user-facing logs.

We use LangChain's current `create_agent` (LangChain 1.x). It runs the
tool-calling loop for us:

    model decides -> tool call -> observation -> model decides -> ... -> final answer

Instead of printing private reasoning, we print safe logs: which tool was
chosen, what input it received and a one-line summary of what it returned.
"""

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI

import config
from tools import ALL_TOOLS

SYSTEM_PROMPT = """You are an autonomous AI research assistant with three tools:

1. web_search      - current information from the internet (news, latest developments).
2. calculator      - ALL arithmetic, percentages and growth/difference calculations.
3. read_local_file - the user's local .txt/.md notes (e.g. research.txt).

Rules:
- Decide which tools the request actually needs. Use ONLY those tools.
  Do not call a tool that is not needed (e.g. no web search for pure arithmetic).
- A request may need several tools. Call them one after another and combine
  the results.
- Never do math yourself; use the calculator. Never invent file contents or
  search results.
- If a tool returns an error, explain it briefly and try a sensible alternative.
- If the user did not provide numbers needed for a calculation, ask for them.
- Final answers must be clear and structured: short headings or bullet points,
  and list source URLs for any web information.
"""

_ACTION_TEXT = {
    "web_search": "Searching the web",
    "calculator": "Performing calculation",
    "read_local_file": "Reading local file",
}


def build_agent():
    """Create the LLM and the agent. Raises ConfigError if the API key is missing."""
    config.validate_config()
    llm = ChatGoogleGenerativeAI(
        model=config.MODEL_NAME,
        temperature=config.TEMPERATURE,
        google_api_key=config.GOOGLE_API_KEY,
    )
    return create_agent(model=llm, tools=ALL_TOOLS, system_prompt=SYSTEM_PROMPT)


def _message_text(content) -> str:
    """Gemini may return a string or a list of content blocks; normalise to text."""
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if isinstance(block, str):
            parts.append(block)
        elif isinstance(block, dict) and block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "".join(parts)


def _summarize_observation(content) -> str:
    """Use the first line of the tool output as a short observation summary."""
    text = _message_text(content).strip()
    first_line = text.splitlines()[0] if text else "(empty result)"
    return first_line if len(first_line) <= 120 else first_line[:117] + "..."


def run_agent(agent, user_query: str, history: list[dict] | None = None) -> str:
    """Run the agent on one query, printing execution logs. Returns the final answer."""
    messages = list(history or []) + [{"role": "user", "content": user_query}]
    final_answer = ""

    print("[AGENT] Analyzing your request...")

    stream = agent.stream(
        {"messages": messages},
        config={"recursion_limit": config.RECURSION_LIMIT},
        stream_mode="updates",
    )

    for chunk in stream:
        for update in chunk.values():
            if not isinstance(update, dict):
                continue
            for msg in update.get("messages") or []:
                if isinstance(msg, AIMessage):
                    if msg.tool_calls:
                        for call in msg.tool_calls:
                            name = call["name"]
                            arg = next(iter(call["args"].values()), "") if call["args"] else ""
                            print(f"[AGENT] Selected tool: {name}")
                            print(f"[ACTION] {_ACTION_TEXT.get(name, 'Running tool')}: {arg}")
                    else:
                        final_answer = _message_text(msg.content)
                elif isinstance(msg, ToolMessage):
                    print(f"[OBSERVATION] {_summarize_observation(msg.content)}")

    print("[AGENT] Preparing final answer...")
    return final_answer.strip() or "I could not produce an answer. Please try rephrasing."
