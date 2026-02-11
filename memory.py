from dotenv import load_dotenv
from qdrant_client import QdrantClient
from fastapi import HTTPException
from mem0 import Memory
import os

load_dotenv()

GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")
QDRANT_API_KEY=os.getenv("QDRANT_API_KEY")
QDRANT_URL=os.getenv("QDRANT_URL")



try:
    # Connecting to Quadrent Cloud
    config = {
        "version": "v1.1",

        "llm": {
            "provider": "gemini",
            "config": {
                "api_key": GEMINI_API_KEY,
                "model": "gemini-2.5-flash"
            }
        },

        "embedder": {
            "provider": "gemini",
            "config": {
                "api_key": GEMINI_API_KEY,
                "model": "models/text-embedding-004"   # → 768 dimensions
            }
        },

        "vector_store": {
            "provider": "qdrant",
            "config": {
                "url": QDRANT_URL,
                "api_key": QDRANT_API_KEY,
                "collection_name": "mem0_memory",
                "embedding_model_dims": 768
            }
        }
    }
    mem_client=Memory.from_config(config)

except Exception as e:
    raise HTTPException(
        status_code=500,
        detail="Qudrant Client Error"
    )
