import os
import numpy
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv() # by default looks of .env

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

EMBED_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")

# Get the embedding of a text from Embedding model
def get_embedding(text):
    response = client.embeddings.create(
        model=os.getenv("EMBED_MODEL"),
        input=text
    )
    return response.data[0].embedding

# Get the ccosine similarity between 2 vectors
def cosine_similarity(A, B):
    dot_prod = numpy.dot(A,B)
    norm_a = numpy.linalg.norm(A)
    norm_b = numpy.linalg.norm(B)
    return dot_prod/(norm_a * norm_b)

# load the documents
def load_documents(folder=KB_FOLDER):
    documents = []

    for name in sorted(os.listdir(folder)):
        if not name.endswith(".txt"):
            continue

        path = os.path.join(folder, name)
        with open(path, "r", encoding="UTF-8") as f:
            documents.append({
                "source":name,
                "text":f.read()
            })

    return documents

# Add embeddings in the documents
def add_embeddings(documents):
    for doc in documents:
        vector = get_embedding(doc["text"])
        doc["vector"] = vector

    return documents

# Search method to search the top_k documents for a user_query
def search(query, documents, top_k = 3):
    query_vector = get_embedding(query)

    result = []

    for doc in documents:
        score = cosine_similarity(query_vector, doc["vector"])

        result.append({
            "score":float(score),
            "source":doc["source"],
            "text":doc["text"],
            "size":len(doc["text"])
        })

    result.sort(key=lambda rec:rec["score"], reverse=True)

    return result[:top_k]

#testing method
def test(user_query, documents, top_k=3):
    print(f"User Query: ", user_query)

    results = search(user_query, documents, top_k)

    for r in results:
        print(f"{r["score"]:.2f} - {r["source"]} - {r["size"]} characters")


documents = load_documents()
documents = add_embeddings(documents)

print(f"We have embedded {len(documents)} documents")

user_query = "How many days I will get for maternity leave?"
test(user_query, documents, 3)