from __future__ import annotations

import unittest

from src.game_strategy_agent.agent import GameStrategyAgent
from src.game_strategy_agent.models import QueryType


class GameStrategyAgentTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.agent = GameStrategyAgent()

    def test_fact_query_triggers_material_lookup(self) -> None:
        response = self.agent.ask("冰晶核心在哪里刷")
        self.assertEqual(response.plan.query_type, QueryType.FACT)
        self.assertIn("material_lookup", [result.tool_name for result in response.tool_results])
        self.assertIn("冰晶核心", response.answer)

    def test_guide_query_triggers_character_and_guide_tools(self) -> None:
        response = self.agent.ask("艾琳怎么培养")
        tool_names = [result.tool_name for result in response.tool_results]
        self.assertEqual(response.plan.query_type, QueryType.GUIDE)
        self.assertIn("character_lookup", tool_names)
        self.assertIn("guide_search", tool_names)
        self.assertIn("角色培养", response.answer)

    def test_combined_query_triggers_structured_match(self) -> None:
        response = self.agent.ask("艾琳配队和材料怎么规划")
        self.assertEqual(response.plan.query_type, QueryType.COMBINED)
        self.assertIn("structured_match", [result.tool_name for result in response.tool_results])
        self.assertIn("资源规划", response.answer)

    def test_multi_turn_context_is_retained(self) -> None:
        self.agent.ask("我想练艾琳")
        response = self.agent.ask("那她的材料去哪里拿")
        self.assertIn("结合历史对话", response.plan.intent_summary)


if __name__ == "__main__":
    unittest.main()
