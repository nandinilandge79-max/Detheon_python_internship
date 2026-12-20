# Autonomous AI Research Agent with Tool Calling

A console-based AI agent built with **LangChain** and **Google Gemini** that reads a
user's request, **decides which tools it needs**, runs them, observes the results and
writes a structured final answer. It can combine several tools in a single request.

| Tool | Name | Purpose |
|------|------|---------|
| Web search | `web_search` | Real-time DuckDuckGo search with source URLs |
| Calculator | `calculator` | Safe math (AST parser, **no `eval()`**) |
| File reader | `read_local_file` | Reads `.txt` / `.md` files inside `data/` only |

---

## How it works

```
USER QUERY
   -> LLM understands the request
   -> LLM decides which tool to call (tool calling)
   -> Tool runs                       [ACTION]
   -> Result returned to the LLM      [OBSERVATION]
   -> LLM decides: another tool, or answer?
   -> FINAL ANSWER
```

This is the **Thought -> Action -> Observation -> Final Answer** cycle (often called the
agent loop). We use `langchain.agents.create_agent`, the current LangChain 1.x way to
build agents. It uses the model's native **tool calling**: each tool's name, docstring and
input type are sent to Gemini, and Gemini replies with structured tool calls.

The console shows **safe execution logs** (selected tool, input, one-line result summary).
Private reasoning is not displayed.

```
[AGENT] Analyzing your request...
[AGENT] Selected tool: web_search
[ACTION] Searching the web: latest LangChain updates
[OBSERVATION] Found 5 results for 'latest LangChain updates'.
[AGENT] Selected tool: calculator
[ACTION] Performing calculation: percent_change(52, 68)
[OBSERVATION] Result: 30.76923077
[AGENT] Preparing final answer...
```

---

## Project structure

```
autonomous-ai-research-agent/
├── app.py              # Console UI (banner, input loop, commands)
├── agent.py            # LLM + agent creation, system prompt, execution logs
├── config.py           # Settings loaded from environment variables
├── tools/
│   ├── __init__.py     # ALL_TOOLS list given to the agent
│   ├── web_search.py   # DuckDuckGo search tool
│   ├── calculator.py   # Safe AST-based calculator
│   └── file_reader.py  # Sandboxed file reader
├── data/research.txt   # Sample file for testing (replace with your own)
├── tests/test_tools.py # Offline tests for calculator and file reader
├── .env.example        # Template for your secrets
├── requirements.txt
└── LICENSE
```

---

## Setup (VS Code)

1. **Python 3.10+** is required (the code uses modern type hints).
2. Open the folder in VS Code, then open a terminal:

```bash
python -m venv .venv
# Windows:        .venv\Scripts\activate
# macOS / Linux:  source .venv/bin/activate

pip install -r requirements.txt
```

3. Get a free Gemini key at https://aistudio.google.com/apikey, then:

```bash
cp .env.example .env        # Windows: copy .env.example .env
```

Open `.env` and paste your key after `GOOGLE_API_KEY=`.

4. Run:

```bash
python app.py
```

5. (Optional) run the offline tests: `pytest`

### Important: check the model name

Gemini model names are retired and replaced regularly. The default is set in `.env`
(`GEMINI_MODEL`). If you get a "model not found" or 404 error, look up a current model at
https://ai.google.dev/gemini-api/docs/models and update `.env`. No code change needed.

---

## Example queries

| Query | Expected tools |
|-------|----------------|
| Search for the latest Python AI libraries and summarize the results. | `web_search` |
| Calculate the percentage increase from 500 to 750. | `calculator` |
| Read research.txt and summarize its contents. | `read_local_file` |
| Search for LangChain updates, calculate the growth from 52 to 68, and compare the findings with research.txt. | all three |

---

## Key design decisions (good for interviews)

1. **`create_agent` instead of old `initialize_agent` / `AgentExecutor`.**
   Older LangChain agent APIs are deprecated. `create_agent` is the supported API in
   LangChain 1.x and runs on LangGraph, which handles the tool loop.
2. **Native tool calling instead of text-parsing (classic ReAct).**
   The model returns structured tool calls, which is more reliable than parsing text.
3. **AST-based calculator instead of `eval()`.**
   `eval()` can run any Python code (e.g. `__import__('os').system(...)`). We parse the
   expression into a tree and allow only numbers, arithmetic operators and a whitelist of
   functions. We also cap exponents so inputs like `9**9**9` cannot freeze the program.
4. **Sandboxed file reader.**
   The path is resolved to an absolute path and must remain inside `data/`. This blocks
   directory traversal such as `../.env`. Only `.txt` and `.md` are allowed.
5. **Tools return error strings instead of crashing.**
   The agent sees `Error: ...` as an observation and can explain it or try another approach.
6. **Tool selection comes from the system prompt + tool descriptions.**
   The agent is told to use only the tools a request needs. Tool docstrings act as the
   "instructions" the model reads when choosing.
7. **Secrets in environment variables.** `.env` is git-ignored; only `.env.example` is committed.
8. **Safety cap on steps** (`RECURSION_LIMIT`) prevents endless tool loops.
9. **Logs without private reasoning.** We print actions and observations, not hidden thoughts.

## Likely interview questions

- *What is the difference between a chain and an agent?* A chain follows fixed steps; an
  agent lets the LLM decide the steps and tools at run time.
- *How does the LLM know which tool to call?* It receives each tool's name, description and
  input schema, and returns a structured tool call when it decides one is needed.
- *Why not `eval()`?* Arbitrary code execution risk. See decision 3.
- *How do you stop path traversal?* Resolve the path and check it is inside `data/`.
- *How could you improve it?* Add Tavily search, PDF support, long-term memory, a Streamlit
  UI, retries, and evaluation tests for tool-selection accuracy.

---

## Limitations

- Web search uses unofficial DuckDuckGo access through `ddgs`, so it may occasionally be
  rate limited. If it fails, the agent reports the error. Tavily is a good paid/free-tier alternative.
- The agent only knows numbers you give it or that it finds; it will ask if values are missing.
- Short conversation memory (last 10 messages) lives only while the program runs.
- `%` in the calculator is modulo (as in Python). For percentages use `percent_change(a, b)`,
  `percent_of(p, x)` or `a / b * 100`.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `GOOGLE_API_KEY is missing` | Create `.env` from `.env.example` and add your key |
| 404 / model not found | Change `GEMINI_MODEL` in `.env` |
| `ImportError: create_agent` | You have an old LangChain. Run `pip install -U -r requirements.txt` |
| Search errors / rate limits | Wait a minute and retry |
| 429 quota error | Free-tier limit reached; wait or use another model |

## License

MIT (replace `<Your Name>` in `LICENSE`).
