from __future__ import annotations

from .models import AgentPlan, QueryType, RetrievedDocument, ToolCall, ToolResult


class MockLLM:
    """
    Deterministic planner/generator that mimics an LLM-centered Agent.
    It can later be replaced by a real model client without changing the orchestrator.
    """

    def plan(self, user_query: str, history_text: str) -> AgentPlan:
        query_type = self._classify_query(user_query)
        intent_summary = self._summarize_intent(user_query, history_text, query_type)
        tool_calls = self._select_tools(user_query, query_type)
        return AgentPlan(
            query_type=query_type,
            intent_summary=intent_summary,
            tool_calls=tool_calls,
            answer_style="structured",
        )

    def _classify_query(self, query: str) -> QueryType:
        if any(token in query for token in ["怎么打", "步骤", "先做什么", "然后"]):
            return QueryType.MULTI_STEP
        if sum(token in query for token in ["配队", "阵容", "培养", "材料"]) >= 2:
            return QueryType.COMBINED
        if any(token in query for token in ["攻略", "推荐", "思路", "培养", "配队"]):
            return QueryType.GUIDE
        return QueryType.FACT

    def _summarize_intent(self, query: str, history_text: str, query_type: QueryType) -> str:
        if history_text:
            return f"结合历史对话，处理一个 {query_type.value} 问题: {query}"
        return f"处理一个 {query_type.value} 问题: {query}"

    def _select_tools(self, query: str, query_type: QueryType) -> list[ToolCall]:
        tool_calls: list[ToolCall] = []

        if any(token in query for token in ["角色", "艾琳", "莱欧", "诺玛", "配队", "培养"]):
            tool_calls.append(ToolCall("character_lookup", query, "查询角色定位、词条和推荐队友"))

        if any(token in query for token in ["材料", "突破", "副本", "掉落", "冰晶核心", "齿轮"]):
            tool_calls.append(ToolCall("material_lookup", query, "查询材料用途与获取路径"))

        if query_type in {QueryType.FACT, QueryType.COMBINED, QueryType.MULTI_STEP}:
            tool_calls.append(ToolCall("wiki_search", query, "补充事实类背景信息"))

        if query_type in {QueryType.GUIDE, QueryType.COMBINED, QueryType.MULTI_STEP}:
            tool_calls.append(ToolCall("guide_search", query, "补充培养、配队或副本打法攻略"))

        if query_type in {QueryType.COMBINED, QueryType.MULTI_STEP} or "配队" in query:
            tool_calls.append(ToolCall("structured_match", query, "对多来源信息做结构化整合"))

        deduplicated: list[ToolCall] = []
        seen = set()
        for tool_call in tool_calls:
            if tool_call.tool_name in seen:
                continue
            deduplicated.append(tool_call)
            seen.add(tool_call.tool_name)
        return deduplicated

    def generate_answer(
        self,
        query: str,
        plan: AgentPlan,
        tool_results: list[ToolResult],
        retrieved_docs: list[RetrievedDocument],
    ) -> str:
        sections = []

        if characters := self._collect_characters(tool_results):
            for name, info in characters.items():
                sections.append(
                    f"- 角色培养: {name} 定位为{info['role']}，核心词条建议 {', '.join(info['core_stats'])}，"
                    f"推荐队友包括 {', '.join(info['recommended_team'])}。"
                )

        if materials := self._collect_materials(tool_results):
            for name, info in materials.items():
                sections.append(
                    f"- 材料获取: {name} 可用于 {', '.join(info['used_for'])}，主要来源为 "
                    f"{', '.join(info['sources'])}。"
                )

        if retrieved_docs:
            concise_docs = "；".join(f"{doc.title}: {doc.content}" for doc in retrieved_docs[:3])
            sections.append(f"- 检索补充: {concise_docs}")

        structured_payload = self._collect_structured(tool_results)
        if structured_payload:
            if structured_payload.get("team_advice"):
                for item in structured_payload["team_advice"]:
                    sections.append(
                        f"- 配队建议: 围绕 {item['character']} 可优先考虑 "
                        f"{', '.join(item['recommended_team'])} 的组合。"
                    )
            if structured_payload.get("priority_rule"):
                sections.append(f"- 资源规划: {structured_payload['priority_rule']}。")

        if not sections:
            sections.append("- 当前样例知识库没有足够信息，建议补充更具体的角色名、材料名或副本名。")

        if plan.query_type == QueryType.MULTI_STEP:
            sections.append("- 操作步骤: 先确认目标角色或副本，再查培养/掉落信息，最后按资源优先级执行。")

        sections.append("- 说明: 以上结论基于当前内置知识库样例数据。")
        return "\n".join(sections)

    def _collect_characters(self, tool_results: list[ToolResult]) -> dict:
        merged = {}
        for result in tool_results:
            merged.update(result.payload.get("characters", {}))
        return merged

    def _collect_materials(self, tool_results: list[ToolResult]) -> dict:
        merged = {}
        for result in tool_results:
            merged.update(result.payload.get("materials", {}))
        return merged

    def _collect_structured(self, tool_results: list[ToolResult]) -> dict:
        for result in tool_results:
            if result.tool_name == "structured_match":
                return result.payload
        return {}
