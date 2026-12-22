import chromadb
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBED_MODEL = os.getenv("EMBED_MODEL") 

# Get the embedding of a text using EMBED_MODEL 
def get_embedding(text):
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )
    return response.data[0].embedding

chunks = {
    "c0":"Leave Policy - Maternity/Paternity Leave\nMaternity leave is 26 weeks of paid leave for the first two children.",
    "c1":"Medical Policy - Maternity Cover\nHospitalization for childbirth is covered up to 75,000 rupees.",
    "c2":"Travel Expense - Reimbursement\nSubmit expense claims within 30 days of the trip. Approved claims are reimbursed within 7 working days.",
    "c3":"Tech Docs - Deployment Windows\nProduction deployments are allowed on Tuesdays and Thursdays between 11 AM and 4 PM.",
}

ids = list(chunks.keys())
documents = list(chunks.values())
embeddings = []

for s in documents:
    embeddings.append(get_embedding(s))

chroma = chromadb.PersistentClient(path="./chromadbStorage")

zorvex_collection = chroma.get_or_create_collection(
    name="zorvex_technology",
    configuration={
        "hnsw":{
            "space":"cosine"
        }
    }
)

zorvex_collection.upsert( # It will update if an Id is existing, otherwise it will insert a new record
    ids=ids,
    documents=documents,
    embeddings=embeddings
)

query="When is the production deployment allowed"

query_embedding = get_embedding(query)

result = zorvex_collection.query(
    query_embeddings=[query_embedding],
    n_results=1
)

print(result["documents"])