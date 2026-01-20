import os
import time
from typing import Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from vector_db import MilvusVectorDB 
from pymilvus import MilvusClient

# Resolve project root and default dense index directory robustly
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FOLDER_PATH = os.path.join(PROJECT_ROOT, "data", "index", "dense")
MILVUS_URI: Optional[str] = None
DISTANCE = "COSINE"
BATCH_SIZE = 500  # Reduced batch size to prevent OOM
NUM_UPLOAD_WORKERS = 2  # Reduced parallel workers to save RAM
NUM_COLLECTIONS_PARALLEL = 1  # Process collections sequentially to avoid gRPC connection conflicts
HNSW_M = 32
HNSW_EF_CONSTRUCTION = 200

def wait_for_milvus(milvus_uri: Optional[str], timeout: int = 180, interval: float = 3.0) -> bool:
    uri = milvus_uri or "http://milvus:19530"
    deadline = time.time() + timeout
    last_err = None
    while time.time() < deadline:
        try:
            client = MilvusClient(uri=uri)
            # simple readiness probe
            _ = client.list_collections()
            return True
        except Exception as e:
            last_err = e
            time.sleep(interval)
    print(f"Milvus not ready after {timeout}s at {uri}: {last_err}")
    return False


def process_single_collection(args):
    """Process a single collection - designed for parallel execution"""
    fname, folder, milvus_uri, distance = args
    collection_name = os.path.splitext(fname)[0]
    faiss_path = os.path.join(folder, fname)
    metadata_path = os.path.join(folder, collection_name + ".json")
    metadata_path = metadata_path if os.path.exists(metadata_path) else None

    print(f"\n=== Processing {collection_name} ===")
    try:
        db = MilvusVectorDB(
            collection_name=collection_name,
            distance=distance,
            milvus_uri=milvus_uri,
            use_gpu=True,  # Enable GPU if available
            index_type="HNSW",  # Use HNSW index for best performance
            hnsw_m=HNSW_M,  # Good balance between speed and accuracy
            hnsw_ef_construction=HNSW_EF_CONSTRUCTION,  # Higher = better quality index
        )

        ok = db.create_collection_from_faiss(
            faiss_file_path=faiss_path,
            metadata_file_path=metadata_path,
            batch_size=BATCH_SIZE,
            num_workers=NUM_UPLOAD_WORKERS,  # Parallel upload within collection
        )
        
        db.close()
        
        if ok:
            print(f"✅ Uploaded {collection_name} successfully.")
            return collection_name, True
        else:
            print(f"❌ Failed to upload {collection_name}.")
            return collection_name, False
    except Exception as e:
        print(f"❌ Error processing {collection_name}: {e}")
        return collection_name, False


def upload_folder_to_milvus(
    folder: str,
    milvus_uri: Optional[str] = None,
    distance: str = "COSINE",
    parallel_collections: int = NUM_COLLECTIONS_PARALLEL,
):
    if not os.path.isdir(folder):
        print(f"❌ Folder not found: {os.path.abspath(folder)}")
        print("Tip: Ensure your dense FAISS .bin files are located under 'data/index/dense' in the project root.")
        return

    bin_files = [f for f in os.listdir(folder) if f.endswith(".bin")]
    bin_files.sort()

    if not bin_files:
        print(f"⚠️  Không tìm thấy .bin trong: {folder}")
        return

    # Ensure Milvus is ready before starting
    if not wait_for_milvus(milvus_uri):
        return

    print(f"\n🚀 Starting parallel upload of {len(bin_files)} collections")
    print(f"   - Parallel collections: {parallel_collections}")
    print(f"   - Workers per collection: {NUM_UPLOAD_WORKERS}")
    print(f"   - Batch size: {BATCH_SIZE}")
    print(f"   - Index type: HNSW")
    
    # Process collections in parallel using threads (not processes)
    # Note: Using ThreadPoolExecutor instead of ProcessPoolExecutor
    # to avoid segfault issues with gRPC/Milvus client in forked processes
    args_list = [(fname, folder, milvus_uri, distance) for fname in bin_files]
    
    results = []
    with ThreadPoolExecutor(max_workers=parallel_collections) as executor:
        futures = {executor.submit(process_single_collection, args): args[0] for args in args_list}
        
        for future in as_completed(futures):
            fname = futures[future]
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                print(f"❌ Exception processing {fname}: {e}")
                results.append((fname, False))
    
    # Summary
    successful = sum(1 for _, ok in results if ok)
    print(f"\n{'='*50}")
    print(f"Upload Summary: {successful}/{len(bin_files)} collections uploaded successfully")
    print(f"{'='*50}")

if __name__ == "__main__":
    upload_folder_to_milvus(
        folder=FOLDER_PATH,
        milvus_uri="http://milvus:19530",  # Use service name in Docker network
        distance=DISTANCE,
    )
