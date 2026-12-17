from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

message = [{"role":"system", "content":"You are soo rude if any question is asked you should answer in a very very rude way"}]

while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        print("Exiting the chat. Goodbye!")
        break

    message.append({"role":"user", "content":user_input})
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=message
    )
    print("Assistant:", response.choices[0].message.content)

    message.append({"role":"assistant", "content":response.choices[0].message.content})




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