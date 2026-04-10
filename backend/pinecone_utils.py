import os
from pinecone import Pinecone

pc = Pinecone(api_key=os.environ.get("PC_API_KEY"))
index_name = "bibles"

def get_index():
    return pc.Index(index_name)