# resume/vectorstore.py
import chromadb
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

def build_vectorstore(user_profile: dict):
    """Convert user profile sections into searchable chunks."""
    chunks = []
    for section, content in user_profile.items():
        if isinstance(content, list):
            chunks.extend([f"{section}: {item}" for item in content])
        else:
            chunks.append(f"{section}: {content}")

    embeddings = OpenAIEmbeddings()
    vectorstore = Chroma.from_texts(chunks, embeddings, persist_directory="./chroma_db")
    return vectorstore