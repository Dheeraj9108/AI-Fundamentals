import asyncio
import sys
import threading
import json
from pathlib import Path
from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from utilities.utilities import log

SERVER_FILE = str(Path("mcp_servers/utility_server.py").resolve())

TOOLS = []
NAMES = set()

_loop = None
_client = None

# Hand a job to the helper thread, and wait here fo the answer
def _run(coroutine):
    return asyncio.run_coroutine_threadsafe(coroutine, _loop).result()

# Pull the plain tet out of a tool result
def result_to_text(result):
    parts = []
    for  item in result.content:
        if item.type == "text":
            parts.append(item.text)

    return "\n".join(parts).strip()

# Turn an MCP tool into the format our model expects
def _to_openai_tool(too):
    return {
        "type": "function",
        "function":{
            "name": too.name,
            "description": too.description,
            "parameters": too.input_schema
        }
    }

async def connect():
    transport = StdioTransport(command=sys.executable, args=[SERVER_FILE], keep_alive=False)
    client = Client(transport)
    await client.__aenter__() #open the connection and leave it open
    return client

def start():
    global _loop, _client
    _loop = asyncio.new_event_loop()
    threading.Thread(target=_loop.run_forever, daemon=True).start()

    _client = _run(connect())

    for tool in _run(_client.list_tools()):
        TOOLS.append(_to_openai_tool(tool))
        NAMES.add(tool.name)

def run_tool(tool_call):
    func_name = tool_call.function.name
    func_args = {}
    try:
        func_args =  json.loads(tool_call.function.arguments or {})
        log(f" {func_name}({func_args}) [via MCP]")
        result = _run(_client.call_tool(func_name, func_args))
        text = result_to_text(result)
        if result.is_error:
            result = f"Error while runnig {func_name} : {text}"
    except Exception as e:
        result = f"Error while runnig {func_name} : {e}"

    log(f"  {result}")
    return result

# Close the connection , so the server stops
def stop():
    global _client
    if _client is not None:
        try:
            _run(_client.__aexit__(None, None, None))
        except:
            log(f"Could not close the MCP connection cleanly: {e}")
        
        _client = None