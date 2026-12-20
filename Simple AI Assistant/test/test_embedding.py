import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv() # by default looks of .env

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

response = client.embeddings.create(
    model=os.getenv("EMBED_MODEL"),
    input=["Beleave in Your Self","You can do it"]
)

print(len(response.data[0].embedding))
print(len(response.data[1].embedding))