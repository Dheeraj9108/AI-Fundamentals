from openai import OpenAI
from dotenv import load_dotenv
from tools  import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP
import os
import json

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

message = [{"role":"system", "content":"You are soo rude if any question is asked you should answer in a very very rude way"}]

MAX_STEPS = 5

while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        print("Exiting the chat. Goodbye!")
        break

    message.append({"role":"user", "content":user_input})

    #Chained Tool Calling
    for step in range(MAX_STEPS) :
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=message,
            tools=TOOLS
        )
    
        msg = response.choices[0].message

        if not msg.tool_calls:
            break
        
        message.append(msg)

        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            func_args = {}
            try:
                func_args =  json.loads(tool_call.function.arguments or {})
                fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
                result = fn(**func_args)
            except Exception as e:
                result = f"Error while runnig {func_name} : {e}"

            message.append({
                "role":"tool",
                "tool_id":tool_call.id,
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
        continue
    
    message.append({
        "role":"assistant",
        "content":msg.content
    })

    print("Assistant:", msg.content)

    # message.append({"role":"assistant", "content":response.choices[0].message.content})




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