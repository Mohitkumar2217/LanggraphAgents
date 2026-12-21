# LanggraphAgents

Hands-on notebooks and examples for building stateful AI agents and multi-agent architectures using **LangGraph**, **LangChain**, **Groq** (`openai/gpt-oss-120b`), **Tavily Search**, and **LangSmith**.

## Tech Stack

- **Python** `>=3.14` (managed with `uv`)
- **LangGraph** (`StateGraph`, `MessagesState`, `ToolNode`, `MemorySaver`, conditional routing)
- **LangChain** (`init_chat_model`, `@tool`, `langchain-groq`, `langchain-tavily`)
- **LangSmith** (tracing & debugging)
- **Jupyter / ipykernel**

## Repository Structure

```text
LanggraphAgents/
├── .env                        # API keys (not committed)
├── .gitignore
├── .python-version             # 3.14
├── pyproject.toml              # Project metadata & uv dependencies
├── requirements.txt            # Pip-compatible dependency list
├── uv.lock                     # Locked dependency versions
├── README.md
└── src/
    ├── 1.basicchatbot.ipynb    # Basic chatbot, tools, ReAct, memory & streaming
    ├── 2.humanintheloop.ipynb  # Human-in-the-loop workflows
    ├── 3.debugging.ipynb       # Agent creation & LangSmith debugging
    ├── 4.multiaiagent.ipynb    # Simple researcher -> writer multi-agent graph
    ├── 5.supervisorstate.ipynb # Supervisor-coordinated multi-agent system
    ├── 6.task.ipynb            # Hierarchical multi-agent system (CEO + 2 teams)
    ├── agent.py                # Standalone tool-calling agent for LangGraph CLI/Studio
    └── langgraph.json          # LangGraph CLI/Studio configuration
```

## Setup

### 1. Install dependencies

Using **uv** (recommended):

```powershell
uv sync
```

Or using **pip**:

```powershell
pip install -r requirements.txt
```

### 2. Configure environment variables

Create a `.env` file in the repository root with your API keys:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
LANGSMITH_API_KEY=your_langsmith_api_key
```

### 3. Select the right Jupyter kernel

In VS Code / Antigravity, open any `.ipynb` file and pick the project virtual environment in the kernel selector:

- `.venv (Python 3.14.x)` → `.venv\Scripts\python.exe`

*(Running with a global Python kernel without `langgraph` installed will raise `ModuleNotFoundError: No module named 'langgraph'`.)*

## Notebooks Overview

| Notebook | Topic | Key Concepts |
| --- | --- | --- |
| [1.basicchatbot.ipynb](src/1.basicchatbot.ipynb) | Basic Chatbot & Tools | `StateGraph`, `add_messages`, Groq chat model, Tavily + custom tools, ReAct pattern, memory, streaming |
| [2.humanintheloop.ipynb](src/2.humanintheloop.ipynb) | Human-in-the-Loop | Interrupts and human approval/feedback loops in stateful graphs |
| [3.debugging.ipynb](src/3.debugging.ipynb) | Agent Creation & Debugging | Creating agents and inspecting runs with LangSmith tracing |
| [4.multiaiagent.ipynb](src/4.multiaiagent.ipynb) | Simple Multi-Agent | `AgentState(MessagesState)`, `researcher_agent`, `writer_agent`, `execute()`, `create_minimal_multi_agent()` |
| [5.supervisorstate.ipynb](src/5.supervisorstate.ipynb) | Supervisor Multi-Agent | `SupervisorState`, structured routing (`RouteDecision`), `researcher`, `analyst`, and `writer` workers with `MemorySaver` |
| [6.task.ipynb](src/6.task.ipynb) | Hierarchical Multi-Agent | Top-level `CEO` delegating to a Research Team (`data_researcher`, `market_researcher`) and a Writing Team (`technical_writer`, `summary_writer`) |

### Hierarchical Multi-Agent Architecture (`src/6.task.ipynb`)

```mermaid
flowchart TD
    START([START]) --> CEO[CEO]
    CEO --> RTL[Research Team Leader]
    CEO --> WTL[Writing Team Leader]
    CEO --> END([END])

    RTL --> DR[Data Researcher]
    RTL --> MR[Market Researcher]
    DR --> RTL
    MR --> RTL

    WTL --> TW[Technical Writer]
    WTL --> SW[Summary Writer]
    TW --> WTL
    SW --> WTL
```

## Running the Standalone Agent (`src/agent.py`)

`src/agent.py` exposes `tool_agent` (configured in `src/langgraph.json`) with LangSmith tracing enabled under project `TestProject`. You can serve it locally with LangGraph CLI if installed:

```powershell
cd src
langgraph dev
```

## Notes for Groq Tool Calling

- Use `init_chat_model("groq:openai/gpt-oss-120b")` when including the `groq:` provider prefix; use `ChatGroq(model="openai/gpt-oss-120b")` without the prefix.
- In Google-style tool docstrings, keep a blank line between `Args:` and `Returns:` so LangChain's schema parser doesn't treat `Returns` as a parameter name.
- When synthesizing tool results with an unbound `llm` on Groq, pass tool outputs in a clean follow-up prompt rather than raw `tool_calls` history to avoid `Tool choice is none, but model called a tool` errors.
