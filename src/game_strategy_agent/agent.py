from __future__ import annotations

import os
from itertools import chain

from .langchain_backend import LangChainGameStrategyAgent
from .llm import MockLLM
from .models import AgentResponse, ConversationState, Message, RetrievedDocument, Role, ToolResult
from .prompts import ANSWER_TEMPLATE, SYSTEM_PROMPT
from .tools import ToolRegistry, build_default_tool_registry


class LocalGameStrategyAgent:
    def __init__(self, llm: MockLLM | None = None, tools: ToolRegistry | None = None) -> None:
        self.llm = llm or MockLLM()
        self.tools = tools or build_default_tool_registry()
        self.state = ConversationState(messages=[Message(role=Role.SYSTEM, content=SYSTEM_PROMPT)])

    def ask(self, user_query: str) -> AgentResponse:
        history_text = self._history_text()
        self.state.messages.append(Message(role=Role.USER, content=user_query))
        plan = self.llm.plan(user_query=user_query, history_text=history_text)

        tool_results: list[ToolResult] = []
        for tool_call in plan.tool_calls:
            result = self.tools.execute(tool_call.tool_name, tool_call.query)
            tool_results.append(result)
            self.state.messages.append(
                Message(
                    role=Role.TOOL,
                    content=f"{tool_call.tool_name}: {result.summary}",
                )
            )

        retrieved_docs = self._flatten_documents(tool_results)
        answer_body = self.llm.generate_answer(
            query=user_query,
            plan=plan,
            tool_results=tool_results,
            retrieved_docs=retrieved_docs,
        )
        evidence = self._build_evidence(tool_results, retrieved_docs)
        answer = ANSWER_TEMPLATE.format(
            query_type=plan.query_type.value,
            intent_summary=plan.intent_summary,
            evidence=evidence,
            answer=answer_body,
        )

        self.state.messages.append(Message(role=Role.ASSISTANT, content=answer))
        self.state.last_plan = plan
        self.state.tool_trace.extend(tool_results)
        return AgentResponse(answer=answer, plan=plan, tool_results=tool_results, retrieved_docs=retrieved_docs)

    def reset(self) -> None:
        self.state = ConversationState(messages=[Message(role=Role.SYSTEM, content=SYSTEM_PROMPT)])

    def _history_text(self) -> str:
        relevant_messages = [message.content for message in self.state.messages if message.role != Role.SYSTEM]
        return "\n".join(relevant_messages[-6:])

    def _flatten_documents(self, tool_results: list[ToolResult]) -> list[RetrievedDocument]:
        flattened: list[RetrievedDocument] = []
        for doc in chain.from_iterable(result.payload.get("documents", []) for result in tool_results):
            flattened.append(
                RetrievedDocument(
                    source=doc["source"],
                    title=doc["title"],
                    content=doc["content"],
                    tags=list(doc["tags"]),
                    score=float(doc.get("score", 0.0)),
                )
            )
        return flattened

    def _build_evidence(self, tool_results: list[ToolResult], retrieved_docs: list[RetrievedDocument]) -> str:
        evidence_lines = [f"- Tool `{result.tool_name}`: {result.summary}" for result in tool_results]
        evidence_lines.extend(f"- Doc `{doc.title}` ({doc.source}, score={doc.score})" for doc in retrieved_docs[:4])
        return "\n".join(evidence_lines) if evidence_lines else "- 无"


class GameStrategyAgent:
    def __init__(
        self,
        backend: str | None = None,
        llm: MockLLM | None = None,
        tools: ToolRegistry | None = None,
    ) -> None:
        self._backend = self._select_backend(backend=backend, llm=llm, tools=tools)

    def ask(self, user_query: str) -> AgentResponse:
        return self._backend.ask(user_query)

    def reset(self) -> None:
        self._backend.reset()

    def _select_backend(
        self,
        backend: str | None,
        llm: MockLLM | None,
        tools: ToolRegistry | None,
    ) -> LocalGameStrategyAgent | LangChainGameStrategyAgent:
        selected_backend = backend or os.environ.get("GAME_STRATEGY_BACKEND", "auto")
        if selected_backend == "local":
            return LocalGameStrategyAgent(llm=llm, tools=tools)

        if selected_backend in {"auto", "langchain"}:
            try:
                return LangChainGameStrategyAgent.from_env()
            except Exception:
                if selected_backend == "langchain":
                    raise

        return LocalGameStrategyAgent(llm=llm, tools=tools)
