# Journal Assistant
A chatbot that helps you keep a journal. You just talk to it, and it decides what to do: save your entry, check your mood, search old entries, or give a breathing exercise.

I built this using LangChain (no LangGraph) as part of learning LLMs, RAG, tool calling and agents.

## What it can do
- Analyze a journal entry (mood, mood score, emotions, themes, summary)
- Save entries permanently
- Search old entries by meaning (for example, "work pressure" can find an entry about "my manager's deadlines")
- Calculate average mood for a date range
- Give a breathing exercise
- Basic safety checks for crisis messages and diagnosis-type replies

## Tech used

- Python
- LangChain (tool calling agent, `AgentExecutor`)
- OpenRouter (LLM)
- SQLite (entries and mood scores)
- RAG , Gaurdrails
- Chroma (vector database)
- HuggingFace embeddings (local)

## Project structure

```
journal_assistant/
├── main.py               # runs the chat loop
├── config.py             # loads API key and creates the LLM
├── journal_analysis.py   # analyzes an entry (structured output)
├── journal_storage.py    # SQLite + Chroma storage and search
├── journal_tools.py      # the 5 tools for the agent
├── journal_agent.py      # agent + input/output guardrails
├── requirements.txt
├── .env
└── data/
    ├── journal.db
    └── chroma_db/
```

## How it works

```
User message
   ↓
Input guardrail (crisis check)
   ↓
Agent (LLM) picks a tool
   ↓
Tool runs (analyze / save / search / mood average / breathing)
   ↓
Agent writes the reply
   ↓
Output guardrail (no diagnosis)
   ↓
Reply shown
```

## Tools

| Tool | What it does |
| --- | --- |
| `analyze_entry` | Analyzes an entry using the LLM |
| `save_entry` | Analyzes and saves the entry |
| `search_journal` | Finds related old entries (RAG) |
| `get_mood_average` | Average mood between two dates |
| `breathing_exercise` | Returns a simple breathing exercise |


## What I learned

How tool calling works, how RAG works with a vector database, and how to combine everything into one agent.