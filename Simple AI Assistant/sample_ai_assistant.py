from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

message = []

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