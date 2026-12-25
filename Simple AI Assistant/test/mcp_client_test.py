from fastmcp import Client
from pathlib import Path
import asyncio

SERVER_FILE = "mcp_servers/knowledge_base/knowledge_base_server.py"

SAMPLE_INPUTS = {"get_city_weather":{"city":"Udupi"}, "search_knowledge_base":{"query":"What is the travel expense policy?"}}

def result_to_text(result):
    parts = []
    for  item in result.content:
        if item.type == "text":
            parts.append(item.text)

    return "\n".join(parts).strip()

async def main():
    async with Client(Path(SERVER_FILE)) as client:
        tools = await client.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tools")

        for tool in tools:
            print(f"Tools       :", tool.name)
            print(f"Description :", tool.description)
            print(f"Inputs      :", tool.input_schema)

            result = await client.call_tool(tool.name, SAMPLE_INPUTS.get(tool.name, {}))
            print(f"Result      :", result_to_text(result))
            print()

asyncio.run(main())
        