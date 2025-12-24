"""Example usage of read_file tool with Ollama."""

import asyncio
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

from file_tools import read_file_tool


async def main():
    model = ChatOllama(model="qwen2.5:3b", num_ctx=8000)

    tools = [read_file_tool]
    agent = create_agent(model, tools)

    # print("=== Example 1: Read first 100 lines ===")
    # result = await agent.ainvoke(
    #     {
    #         "messages": [
    #             HumanMessage(content="Read the first 100 lines of /home/partha/git-repos/read-file-tool/README.md")
    #         ]
    #     }
    # )
    # print(result["messages"][-1].content)

    # print("\n=== Example 2: Read specific line range ===")
    # result = await agent.ainvoke(
    #     {"messages": [HumanMessage(content="Read lines 50-150 of /home/partha/git-repos/read-file-tool/README.md")]},
    # )
    # print(result["messages"][-1].content)

    print("\n=== Example 3: Read entire file ===")
    result = await agent.ainvoke(
        {"messages": [HumanMessage(content="From /home/partha/git-repos/read-file-tool/pyproject.toml, read ONLY what dependencies are there for the project.")]}
    )
    print(result["messages"][-1].content)

    print("\n=== Example 4: Read non-existent file ===")
    result = await agent.ainvoke(
        {"messages": [HumanMessage(content="Try reading /examples/agents.py")]}
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
