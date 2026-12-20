"""Console interface for the Autonomous AI Research Agent.

Run with:  python app.py
"""

import config
from agent import build_agent, run_agent

LINE = "=" * 50
MAX_HISTORY_MESSAGES = 10  # keep short memory so follow-up questions work

BANNER = f"""{LINE}
       AUTONOMOUS AI RESEARCH AGENT
{LINE}
An intelligent agent that chooses between web search,
a safe calculator and a local file reader to answer you.

Type 'help' for commands, 'exit' to quit.
"""

HELP = """Commands:
  help   - show this message
  tools  - list the agent's tools
  clear  - forget the conversation history
  exit   - quit

Example queries:
  Calculate the percentage increase from 500 to 750.
  Read research.txt and summarize its contents.
  Search for the latest Python AI libraries and summarize the results.
  Search for LangChain updates, calculate the growth from 52 to 68,
  and compare the findings with research.txt.
"""

TOOLS_INFO = """Tools:
  web_search       - real-time DuckDuckGo search with source URLs
  calculator       - safe AST-based math (no eval)
  read_local_file  - reads .txt/.md files inside the data/ folder only
"""


def main() -> None:
    print(BANNER)

    try:
        agent = build_agent()
    except config.ConfigError as exc:
        print(f"[ERROR] {exc}")
        return
    except Exception as exc:
        print(f"[ERROR] Could not start the agent: {exc}")
        return

    print(f"Model: {config.MODEL_NAME}\n")
    history: list[dict] = []

    while True:
        try:
            query = input("You > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not query:
            continue
        command = query.lower()
        if command in {"exit", "quit"}:
            print("Goodbye!")
            break
        if command == "help":
            print(HELP)
            continue
        if command == "tools":
            print(TOOLS_INFO)
            continue
        if command == "clear":
            history.clear()
            print("Conversation history cleared.\n")
            continue

        print()
        try:
            answer = run_agent(agent, query, history)
        except KeyboardInterrupt:
            print("\n[AGENT] Request cancelled.\n")
            continue
        except Exception as exc:  # API quota, network, invalid model name, ...
            print(f"[ERROR] {type(exc).__name__}: {exc}\n")
            continue

        print(f"\n{LINE}\nFINAL ANSWER\n{LINE}\n{answer}\n")

        history += [
            {"role": "user", "content": query},
            {"role": "assistant", "content": answer},
        ]
        history = history[-MAX_HISTORY_MESSAGES:]


if __name__ == "__main__":
    main()
