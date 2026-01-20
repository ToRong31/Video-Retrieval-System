import sys
import os
from pymilvus import MilvusClient

def clear_all_collections(milvus_uri: str = "http://milvus:19530"):
    print(f"Connecting to Milvus at {milvus_uri}...")
    try:
        client = MilvusClient(uri=milvus_uri)
    except Exception as e:
        # Fallback to localhost if default fails (e.g. running outside docker)
        print(f"Failed to connect to {milvus_uri}: {e}")
        milvus_uri = "http://localhost:19530"
        print(f"Retrying with {milvus_uri}...")
        try:
            client = MilvusClient(uri=milvus_uri)
        except Exception as e2:
             print(f"Failed to connect to localhost: {e2}")
             return

    collections = client.list_collections()
    print(f"Found {len(collections)} collections: {collections}")
    
    if not collections:
        print("No collections to delete.")
        return

    print("Deleting all collections...")
    for name in collections:
        try:
            client.drop_collection(name)
            print(f"✅ Dropped collection: {name}")
        except Exception as e:
            print(f"❌ Failed to drop {name}: {e}")

    print("All collections cleared.")

if __name__ == "__main__":
    uri = "http://milvus:19530"
    if len(sys.argv) > 1:
        uri = sys.argv[1]
    clear_all_collections(uri)

