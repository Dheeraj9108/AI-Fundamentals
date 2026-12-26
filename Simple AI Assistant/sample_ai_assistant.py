# standard library imports
import os
import atexit
# Third paty imports
from openai import OpenAI
from dotenv import load_dotenv

# Local modules
import mcp_client
from tools  import TOOLS as LOCAL_TOOLS, run_tool as run_local_tool
from utilities.utilities import log
from types import SimpleNamespace
from memory import list_chats, load_chat, save_chat


load_dotenv() # by default looks of .env

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

mcp_client.start() # Start the MCP client and connect to the server
atexit.register(mcp_client.stop) # Ensure the MCP client is stopped when the program exits

TOOLS = LOCAL_TOOLS + mcp_client.TOOLS

SYSTEM_MESSAGE = {"role":"system", "content":"You are a helpful, humble assistant for Zorvex Technologies employees. "
        "Answer general questions (programming, science, advice) from your own knowledge. "
        "Use get_current_time, get_city_weather and get_user_city only for the current time, the weather, or the user's city. "
        "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, "
        "you MUST first call search_knowledge_base. "
        "Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. "
        "After the answer, cite the source like (leave_policy.txt #3). "
        "If the returned text does not contain the answer, say exactly: I could not find this in the knowledge base. "
        "Keep answers under 100 words."}

message = [SYSTEM_MESSAGE]

MAX_STEPS = 5
chat_file_path = None

def stream_chat(history):
    stream = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=history,
                tools=TOOLS,
                stream=True
            )

    full_response = ""
    calls = {}
    label_printed = False

    # Streaming started
    try:
        for chunk in stream:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta

            # Content Streaming : Do we have message (content) from LLM

            if delta.content:
                if not label_printed:
                    print("Assistant: ", end="", flush=True)
                    label_printed = True
                print(delta.content, end="", flush=True)
                full_response+=delta.content

            # Tool Calls
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments=""))
                )

                if tc.id:
                    obj.id = tc.id

                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments 
    except KeyboardInterrupt:
        print("\n Stopped By You")
        calls = {}
    
    if label_printed:
        print() # Move to next line after the assistants response

    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])

    return full_response, calls_list


def build_tool_calls_payload(tool_calls):
    """
    Converts our collected tool calls into the dict format that the API expects inside an assistant message.
    """

    payload = []

    for tool_call in tool_calls :
        tool_call_dict = {
            "id":tool_call.id,
            "type":"function",
            "function":{
                "name":tool_call.function.name,
                "arguments":tool_call.function.arguments
            }
        }
        payload.append(tool_call_dict)

        return payload

# Before starting the chat, offer user to resume the last message
existing_chats = list_chats()

if existing_chats:
    last_chat = existing_chats[0]
    answer = input(f'Countinue your last chat {last_chat["title"]}? (y/n): ')

    if answer.lower() == "y":
        data = load_chat(last_chat['path'])
        if data is not None:
            message = [SYSTEM_MESSAGE] + data['messages']
            chat_file_path = last_chat['path']
            print(f"Resumed {last_chat['title']} with {len(data['messages'])} messages.")

def show_chats(chats):
    chat_number = 1
    for chat in chats:
        print(f"{chat_number}. {chat['title']} (Updated: {chat['updated']}, Messages: {chat['count']})")
        chat_number += 1

# Run a tool call using the appropriate method based on the tool's name. If the tool is a local tool, use run_local_tool; otherwise, use mcp_client.run_tool.
def run_tool(tool_call):
    """
    Run a tool call using the appropriate method based on the tool's name.
    If the tool is a local tool, use run_local_tool; otherwise, use mcp_client.run_tool.
    """
    if tool_call.function.name in mcp_client.NAMES:
        return mcp_client.run_tool(tool_call)
    else:
        return run_local_tool(tool_call)

while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        print("Exiting the chat. Goodbye!")
        break

    # User can also give commands like /new, /chats, /resume
    command = user_input.strip().lower()
    if command == "/new":
        message = [SYSTEM_MESSAGE]
        chat_file_path = None
        print("Started a new chat. The old one is still saved.")
        continue

    if command == "/chats":
        chats = list_chats()
        if chats:
            show_chats(chats)
        else :
            print("No saved chats found.")
        continue

    if command == "/resume":
        chats = list_chats()
        if not chats:
            print("No saved chats found.")
            continue

        show_chats(chats)
        choice = input("Enter the chat number to resume (Press Enter to cancel): ")
        choice = choice.strip()

        if not choice:
            continue

        if not choice.isdigit() or not (1<= int(choice) <= len(chats)):
            print("Cancelled Invalid Choice.")
            continue
        picked_chat = chats[int(choice)-1]
        data = load_chat(picked_chat["path"])
        if data is None:
            print("Choosen chat could not be loaded")
            continue
        message = [SYSTEM_MESSAGE] + data["messages"]
        chat_file_path = picked_chat["path"]
        print(f"Resumed: {picked_chat["title"]} {len(data["messages"])} messages")
        continue

    message.append({"role":"user", "content":user_input})

    #Chained Tool Calling
    for step in range(MAX_STEPS) :
        full_response, tool_calls = stream_chat(message)
        if not tool_calls:
            break

        log(f"Step {step+1}: model requested {len(tool_calls)} tool calls")
        
        message.append({
            "role":"assistant",
            "content": full_response,
            "tool_calls": build_tool_calls_payload(tool_calls)
        })

        for tool_call in tool_calls:
            result = run_tool(tool_call)
            message.append({
                "role":"tool",
                "tool_call_id":tool_call.id,
                "content": str(result)
            })
    else :
        # Ran out of steps. The model never gave the final answer 
        fallback = "Sorry, I could not finish this within the step limit."
        message.append({
            "role":"assistant",
            "content": fallback
        })

        print("Assistant:", fallback)
        chat_file_path = save_chat(chat_file_path, message[1:])
        continue

    message.append({"role":"assistant", "content":full_response})
    chat_file_path = save_chat(chat_file_path, message[1:])




























# (Role) System : Set behaviour personality  
    # -> Instruction that tells the LLM how to behave
    # -> What Personality to adopt
    # -> What rules/boundaries/contraint to follow
    #     eg : Formal, Friendly, Technical, Concise Response, Response within 100 words etc...
    # Convention
    #   to be first in the message   
        # {
        #     "role":"system",
        #     "content":"You are a lawyer"
        # }


# OpenAI format for tool calling
# {
#     "type":"function",
#     "function": {
#         "name":"function_name",
#         "description":"what it does and when to use it",
#         "parameters":{
#             "type":"object",
#             "properties":{
#                 "argument_name_1":{
#                     "type":"string",
#                     "description":"what this argument is"
#                 },
#                 "argument_name_2":{
#                     "type":"string",
#                     "enum":["option_a","option_b"],
#                     "description":"what this argument is"
#                 },
#                 "argument_name_3":{
#                     "type":"array",
#                     "items":{"type", "string"},
#                     "description":"what this argument is"
#                 },
#             },
#             "required":["argument_name_1"]
#         }
#     }
# }

# limitations
# -> Every tool calling for loop costs time and token
# -> Chained tool calling can run indefinitly
# -> if a tool returns worng result and that result is passed to next tools can cause cascading worng answers
# -> small models struggle with multi-step planning, can call tools in wrong order.
# -> Since LLM is non deterministic it becomes difficult to debug.
# -> Prompt injecttion

# Printing Debug logs
# -> It should be clear and concise
# -> Short meaningfull
# -> Different color
# -> one method which receive the debug log and its only resposibility to print them
# -> Use a standard logging library
# -> Put logs where we have chances of failure

# -> log what & how many tools model requested
# -> log tool name | arguments
# -> log result from tool
# -> keep such utilities in a seperate file