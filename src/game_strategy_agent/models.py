from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class QueryType(str, Enum):
    FACT = "fact_lookup"
    GUIDE = "guide_recommendation"
    COMBINED = "combined_query"
    MULTI_STEP = "multi_step_reasoning"


class Role(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


@dataclass(slots=True)
class Message:
    role: Role
    content: str


@dataclass(slots=True)
class RetrievedDocument:
    source: str
    title: str
    content: str
    tags: list[str]
    score: float = 0.0


@dataclass(slots=True)
class ToolResult:
    tool_name: str
    summary: str
    payload: dict[str, Any]


@dataclass(slots=True)
class ToolCall:
    tool_name: str
    query: str
    reason: str


@dataclass(slots=True)
class AgentPlan:
    query_type: QueryType
    intent_summary: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    answer_style: str = "structured"


@dataclass(slots=True)
class ConversationState:
    messages: list[Message] = field(default_factory=list)
    tool_trace: list[ToolResult] = field(default_factory=list)
    last_plan: AgentPlan | None = None


@dataclass(slots=True)
class AgentResponse:
    answer: str
    plan: AgentPlan
    tool_results: list[ToolResult]
    retrieved_docs: list[RetrievedDocument]


@dataclass(slots=True)
class StructuredAgentOutput:
    query_type: str
    intent_summary: str
    evidence: list[str]
    answer: str
