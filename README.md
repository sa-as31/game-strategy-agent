# Game Strategy Agent

`game-strategy-agent` is a fast replica of a game guide Agent built with a `LLM + RAG + Tool Calling` architecture.

The project now includes a LangChain-based backend that uses `create_agent`, `@tool`, `init_chat_model`, and structured output. If LangChain is unavailable or cannot initialize a model, the project falls back to the local deterministic backend so the repo still runs in a minimal environment.

1. Parse user intent from the current turn and conversation history.
2. Classify the request into fact lookup, strategy recommendation, combined query, or multi-step reasoning.
3. Invoke tools for wiki lookup, character lookup, material lookup, and guide retrieval.
4. Merge retrieved context with tool results.
5. Generate a structured answer.

## Structure

- `src/game_strategy_agent/models.py`: data models for messages, documents, plans, and answers.
- `src/game_strategy_agent/mock_data.py`: built-in sample game data.
- `src/game_strategy_agent/retrieval.py`: lightweight retrieval and ranking.
- `src/game_strategy_agent/tools.py`: tool layer exposed to the Agent.
- `src/game_strategy_agent/llm.py`: deterministic fallback planner and answer synthesizer.
- `src/game_strategy_agent/langchain_backend.py`: LangChain agent wiring and structured output handling.
- `src/game_strategy_agent/agent.py`: backend selection and public agent wrapper.
- `src/game_strategy_agent/cli.py`: local interactive demo.
- `tests/test_agent.py`: unit and integration coverage.

## Run

```bash
python -m src.game_strategy_agent.cli
python -m unittest discover -s tests -p 'test_*.py'
```

## LangChain setup

- Set `GAME_STRATEGY_BACKEND=langchain` to force the LangChain backend.
- Set `GAME_STRATEGY_MODEL=openai:gpt-5.4` or another `provider:model` value supported by `init_chat_model`.
- Set `GAME_STRATEGY_BACKEND=local` to force the deterministic fallback.

## Extension points

- Replace the lexical retriever with vector search or hybrid search.
- Add new tools by implementing `Tool` and registering them in `build_default_tool_registry()` or `build_langchain_tools()`.
- Expand `mock_data.py` into external JSON, DB, or wiki ingestion pipelines.
