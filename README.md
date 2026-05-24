# 📚 NotebookLM Agent

A LangChain-powered research agent that searches the web, collects sources on any topic, lets you review and approve them (Human-in-the-Loop), and generates a summary — inspired by Google's NotebookLM.

## Features

- 🔍 Autonomous web search using **Tavily** (multiple queries per topic)
- 🧠 **Memory** via LangGraph `MemorySaver` checkpointer
- 🙋 **Human-in-the-Loop** — review and approve sources before summarization
- 🖥️ Clean **Streamlit UI** with checkbox source selection

## Tech Stack

- [LangChain](https://www.langchain.com/) + [LangGraph](https://langchain-ai.github.io/langgraph/)
- [Tavily Search](https://tavily.com/) — AI-optimized web search
- [Streamlit](https://streamlit.io/) — UI
- OpenAI `gpt-4o-mini`

## Setup

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd <repo-folder>

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API keys
cp .env.example .env
# Edit .env and fill in your keys:
#   OPENAI_API_KEY=...
#   TAVILY_API_KEY=...

# 4. Run
streamlit run app.py
```

Get your keys:
- OpenAI: https://platform.openai.com/api-keys
- Tavily: https://app.tavily.com/

## How It Works

1. Enter a research topic in the UI
2. The agent runs 3–5 search queries autonomously via Tavily
3. You review the collected sources and check/uncheck what you want
4. Click "Approve & Summarize" — the agent generates a summary from your selected sources

## Example Topics

- `Quantum computing applications in medicine`
- `History of the Israeli-Palestinian conflict`
- `Best practices for microservices architecture`
- `Climate change effects on agriculture`
- `Large language models — how they work`
