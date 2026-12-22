from datetime import datetime
from utilities.utilities import log
from rag import search
import json
import requests

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status() # This will raise HTTP error if something goes wrong
    return response.text 

def search_knowledge_base(query):
    results = search(query, 2)
    log(f" Knowledge base Search: {query}")

    blocks = []
    for r in results:
        log(f" {r["score"]:.2f} - {r["source"]} #{r["chunk_id"]}")

        sourceFileName = r["source"]
        chunkId = r["chunk_id"]
        chunkText = r["text"]

        header = f"[{sourceFileName} #{chunkId}]"
        block = f"{header}\n{chunkText}"
        blocks.append(block)

    return "\n\n".join(blocks)

def run_tool(tool_call):
    func_name = tool_call.function.name
    func_args = {}
    try:
        func_args =  json.loads(tool_call.function.arguments or {})
        log(f" {func_name}({func_args})")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result = fn(**func_args)
    except Exception as e:
        result = f"Error while runnig {func_name} : {e}"

    log(f"  {result}")
    return result

TOOLS = [
    {
        "type":"function",
        "function": {
            "name":"get_current_time",
            "description":"Returns the current date and time as a formatted string",
            "parameters" : {
                "type":"object",
                "properties":{}
            }
        }
    },
    {
        "type":"function",
        "function": {
            "name":"get_city_weather",
            "description":"Returns the current weather of a given city",
            "parameters" : {
                "type":"object",
                "properties":{
                    "city": {
                        "type":"string",
                        "description":"city to get the weather for"
                    }
                },
                "required":["city"]
            }
        }
    },
    {
        "type":"function",
        "function": {
            "name":"search_knowledge_base",
            "description":"Search the Zorvext Technologies company knowledge base: leave medial, HR, hiring, tech, incident reports and travel expense policies. Use it for any question about company policies or documents. Returns the most relevant passages with their source.",
            "parameters" : {
                "type":"object",
                "properties":{
                    "query":{
                        "type":"",
                        "description":"The users question, rewritten as a shor, self-contained search query."
                    },
                },
                "required":["query"]
            }
        }
    },
]

FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "search_knowledge_base": search_knowledge_base
}


# taskkill /F /IM "ollama.exe"
# taskkill /F /IM "ollama app.exe"