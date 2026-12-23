import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CHAT_FOLDER = os.getenv("CHAT_FOLDER")

# Load one chat. Return None if the file is missing, broken or not a chat
def load_chat(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

# list saved chats, most recently used first.
def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []

    chats = []
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue

        path = os.path.join(CHAT_FOLDER, chat_file_name)
        data = load_chat(path)
        if data is None :
            print(f"Skipped unreadable file {chat_file_name}")
            continue

        chats.append({
            "path":path,
            "title":data.get("title"),
            "updated":data.get("updated"),
            "count":len(data["messages"])
        })

    chats.sort(key=lambda chat:chat["updated"], reverse=True)
    return chats

# Save a chat. path=None meance new chat, so we create a file name.
# Return the path of the chat file. 
def save_chat(path, messages):
    os.makedirs(CHAT_FOLDER, exist_ok=True)

    if path is None:
        file_name = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
        path = os.path.join(CHAT_FOLDER,f"{file_name}.json")

    data = {
        "title":messages[0]["content"][:20],
        "updated":datetime.now().strftime("%Y-%m-%d %H-%M-%S"),
        "messages":messages
    }

    temp_path = path + ".tmp"

    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    os.replace(temp_path, path)

    return path