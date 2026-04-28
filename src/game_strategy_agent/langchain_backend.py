from __future__ import annotations

import os
from dataclasses import dataclass

from .models import AgentResponse, RetrievedDocument, StructuredAgentOutput, ToolResult
from .prompts import SYSTEM_PROMPT
from .retrieval import KnowledgeHub
from .tools import build_langchain_tools, deserialize_tool_result


@dataclass(slots=True)
class LangChainBackendConfig:
    model: str = "openai:gpt-5.4"
    temperature: float = 0.0


class LangChainGameStrategyAgent:
    def __init__(self, config: LangChainBackendConfig | None = None) -> None:
        from langchain.agents import create_agent
        from langchain.chat_models import init_chat_model

        self.config = config or LangChainBackendConfig(
            model=os.environ.get("GAME_STRATEGY_MODEL", "openai:gpt-5.4"),
            temperature=float(os.environ.get("GAME_STRATEGY_TEMPERATURE", "0")),
        )
        self.knowledge_hub = KnowledgeHub()
        self.tools = build_langchain_tools(self.knowledge_hub)
        self.model = init_chat_model(self.config.model, temperature=self.config.temperature)
        self.agent = create_agent(
            model=self.model,
            tools=self.tools,
            system_prompt=SYSTEM_PROMPT,
            response_format=StructuredAgentOutput,
        )

    @classmethod
    def from_env(cls) -> "LangChainGameStrategyAgent":
        return cls()

    def ask(self, user_query: str) -> AgentResponse:
        result = self.agent.invoke({"messages": [{"role": "user", "content": user_query}]})
        structured = self._normalize_structured_response(result.get("structured_response"))
        tool_results = self._extract_tool_results(result.get("messages", []))
        retrieved_docs = self._extract_retrieved_docs(tool_results)

        answer = self._format_answer(structured, tool_results, retrieved_docs)
        return AgentResponse(
            answer=answer,
            plan=self._build_plan(structured, tool_results),
            tool_results=tool_results,
            retrieved_docs=retrieved_docs,
        )

    def reset(self) -> None:
        return None

    def _extract_tool_results(self, messages: list[object]) -> list[ToolResult]:
        tool_results: list[ToolResult] = []
        for message in messages:
            tool_name = getattr(message, "name", None)
            content = getattr(message, "content", None)
            if not tool_name or content is None or not isinstance(content, str):
                continue
            try:
                tool_results.append(deserialize_tool_result(content))
            except Exception:
                continue
        return tool_results

    def _normalize_structured_response(self, structured_response: object) -> StructuredAgentOutput:
        if isinstance(structured_response, StructuredAgentOutput):
            return structured_response
        if isinstance(structured_response, dict):
            return StructuredAgentOutput(
                query_type=str(structured_response.get("query_type", "fact_lookup")),
                intent_summary=str(structured_response.get("intent_summary", "")),
                evidence=[str(item) for item in structured_response.get("evidence", [])],
                answer=str(structured_response.get("answer", "")),
            )

        return StructuredAgentOutput(
            query_type=str(getattr(structured_response, "query_type", "fact_lookup")),
            intent_summary=str(getattr(structured_response, "intent_summary", "")),
            evidence=[str(item) for item in getattr(structured_response, "evidence", [])],
            answer=str(getattr(structured_response, "answer", "")),
        )

    def _extract_retrieved_docs(self, tool_results: list[ToolResult]) -> list[RetrievedDocument]:
        retrieved_docs: list[RetrievedDocument] = []
        for result in tool_results:
            for doc in result.payload.get("documents", []):
                retrieved_docs.append(
                    RetrievedDocument(
                        source=doc["source"],
                        title=doc["title"],
                        content=doc["content"],
                        tags=list(doc["tags"]),
                        score=float(doc.get("score", 0.0)),
                    )
                )
        return retrieved_docs

    def _build_plan(self, structured: StructuredAgentOutput, tool_results: list[ToolResult]):
        from .models import AgentPlan, QueryType, ToolCall

        query_type = QueryType(structured.query_type)
        tool_calls = [ToolCall(tool_name=result.tool_name, query="", reason="LangChain tool execution result") for result in tool_results]
        return AgentPlan(
            query_type=query_type,
            intent_summary=structured.intent_summary,
            tool_calls=tool_calls,
            answer_style="structured",
        )

    def _format_answer(
        self,
        structured: StructuredAgentOutput,
        tool_results: list[ToolResult],
        retrieved_docs: list[RetrievedDocument],
    ) -> str:
        evidence_lines = list(structured.evidence)
        if tool_results:
            evidence_lines.extend(f"- Tool `{result.tool_name}`: {result.summary}" for result in tool_results)
        if retrieved_docs:
            evidence_lines.extend(f"- Doc `{doc.title}` ({doc.source}, score={doc.score})" for doc in retrieved_docs[:4])

        return "\n".join(
            [
                f"问题类型: {structured.query_type}",
                f"任务理解: {structured.intent_summary}",
                "",
                "关键信息:",
                *evidence_lines,
                "",
                "回答:",
                structured.answer,
            ]
        )
