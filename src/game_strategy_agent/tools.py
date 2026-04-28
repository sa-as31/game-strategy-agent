from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any

from .mock_data import CHARACTERS, MATERIALS
from .models import ToolResult
from .retrieval import KnowledgeHub


@dataclass(slots=True)
class Tool:
    name: str

    def run(self, query: str) -> ToolResult:
        raise NotImplementedError


class WikiSearchTool(Tool):
    def __init__(self, knowledge_hub: KnowledgeHub) -> None:
        super().__init__(name="wiki_search")
        self.knowledge_hub = knowledge_hub

    def run(self, query: str) -> ToolResult:
        documents = self.knowledge_hub.search_wiki(query)
        summary = "未命中 Wiki 内容。" if not documents else "；".join(doc.title for doc in documents)
        return ToolResult(
            tool_name=self.name,
            summary=summary,
            payload={"documents": [asdict(doc) for doc in documents]},
        )


class GuideSearchTool(Tool):
    def __init__(self, knowledge_hub: KnowledgeHub) -> None:
        super().__init__(name="guide_search")
        self.knowledge_hub = knowledge_hub

    def run(self, query: str) -> ToolResult:
        documents = self.knowledge_hub.search_guides(query)
        summary = "未命中攻略内容。" if not documents else "；".join(doc.title for doc in documents)
        return ToolResult(
            tool_name=self.name,
            summary=summary,
            payload={"documents": [asdict(doc) for doc in documents]},
        )


class CharacterLookupTool(Tool):
    def __init__(self) -> None:
        super().__init__(name="character_lookup")

    def run(self, query: str) -> ToolResult:
        matches = {name: info for name, info in CHARACTERS.items() if name in query}
        summary = "未识别到角色。" if not matches else f"匹配到 {', '.join(matches)}"
        return ToolResult(tool_name=self.name, summary=summary, payload={"characters": matches})


class MaterialLookupTool(Tool):
    def __init__(self) -> None:
        super().__init__(name="material_lookup")

    def run(self, query: str) -> ToolResult:
        matches = {name: info for name, info in MATERIALS.items() if name in query}
        summary = "未识别到材料。" if not matches else f"匹配到 {', '.join(matches)}"
        return ToolResult(tool_name=self.name, summary=summary, payload={"materials": matches})


class StructuredMatchTool(Tool):
    def __init__(self) -> None:
        super().__init__(name="structured_match")

    def run(self, query: str) -> ToolResult:
        team_advice = []
        if "配队" in query or "阵容" in query:
            for name, info in CHARACTERS.items():
                if name in query:
                    team_advice.append({"character": name, "recommended_team": info["recommended_team"]})

        priority = "角色突破 > 核心技能 > 通用资源囤积" if "材料" in query or "培养" in query else "按当前问题未触发规划策略"
        summary = "生成结构化匹配结果"
        return ToolResult(
            tool_name=self.name,
            summary=summary,
            payload={"team_advice": team_advice, "priority_rule": priority},
        )


class ToolRegistry:
    def __init__(self, tools: list[Tool]) -> None:
        self._tools = {tool.name: tool for tool in tools}

    def get(self, name: str) -> Tool:
        return self._tools[name]

    def execute(self, name: str, query: str) -> ToolResult:
        return self.get(name).run(query)


def build_default_tool_registry() -> ToolRegistry:
    knowledge_hub = KnowledgeHub()
    return ToolRegistry(
        [
            WikiSearchTool(knowledge_hub),
            GuideSearchTool(knowledge_hub),
            CharacterLookupTool(),
            MaterialLookupTool(),
            StructuredMatchTool(),
        ]
    )


def serialize_tool_result(result: ToolResult) -> str:
    return json.dumps(
        {
            "tool_name": result.tool_name,
            "summary": result.summary,
            "payload": result.payload,
        },
        ensure_ascii=False,
    )


def deserialize_tool_result(content: str) -> ToolResult:
    data = json.loads(content)
    return ToolResult(
        tool_name=data["tool_name"],
        summary=data["summary"],
        payload=data["payload"],
    )


def build_langchain_tools(knowledge_hub: KnowledgeHub) -> list[Any]:
    from langchain.tools import tool

    @tool
    def wiki_search(query: str) -> str:
        """Search wiki-style facts for characters, materials, and game systems."""
        return serialize_tool_result(WikiSearchTool(knowledge_hub).run(query))

    @tool
    def guide_search(query: str) -> str:
        """Search guide documents for builds, teams, and dungeon strategies."""
        return serialize_tool_result(GuideSearchTool(knowledge_hub).run(query))

    @tool
    def character_lookup(query: str) -> str:
        """Look up character role, strengths, stats, and recommended teams."""
        return serialize_tool_result(CharacterLookupTool().run(query))

    @tool
    def material_lookup(query: str) -> str:
        """Look up materials, drop locations, and usage."""
        return serialize_tool_result(MaterialLookupTool().run(query))

    @tool
    def structured_match(query: str) -> str:
        """Merge multiple sources into a structured recommendation."""
        return serialize_tool_result(StructuredMatchTool().run(query))

    return [wiki_search, guide_search, character_lookup, material_lookup, structured_match]
