from __future__ import annotations

from .agent import GameStrategyAgent


def main() -> None:
    agent = GameStrategyAgent()
    print("Game Strategy Agent CLI")
    print("输入问题开始对话，输入 `reset` 清空上下文，输入 `exit` 结束。")

    while True:
        user_input = input("\n你: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "exit":
            print("已退出。")
            break
        if user_input.lower() == "reset":
            agent.reset()
            print("上下文已清空。")
            continue

        response = agent.ask(user_input)
        print("\nAgent:")
        print(response.answer)


if __name__ == "__main__":
    main()
