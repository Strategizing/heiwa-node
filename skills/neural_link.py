
import os
import chromadb
from chromadb.utils import embedding_functions
import logging

# Logging
logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
logger = logging.getLogger("neural_link")

# CONFIGURATION
# Determine paths relative to repo root
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
KB_ROOT = os.path.join(REPO_ROOT, ".heiwa/kb")
DB_PATH = os.path.join(REPO_ROOT, "db_vector")
COLLECTION_NAME = "heiwa_knowledge"

def get_collection():
    """Initialize ChromaDB collection."""
    # Ensure DB directory exists (Chroma creates it, but good to check permissions implicitly)
    if not os.path.exists(DB_PATH):
        os.makedirs(DB_PATH)
        
    client = chromadb.PersistentClient(path=DB_PATH)
    
    # Use default lightweight embedding model (all-MiniLM-L6-v2)
    # This runs locally on CPU perfectly fine.
    ef = embedding_functions.DefaultEmbeddingFunction()
    
    return client.get_or_create_collection(name=COLLECTION_NAME, embedding_function=ef)

def ingest():
    """Scans KB_ROOT and REPO_ROOT (internal code), chunks text, and feeds the Vector DB."""
    logger.info(f"--- NEURAL LINK: INGESTING ---")
    
    collection = get_collection()
    
    ids = []
    documents = []
    metadatas = []
    doc_count = 0
    total_chunks = 0
    
    # helper for processing a file
    def process_file(path, source_type):
        nonlocal doc_count, total_chunks, ids, documents, metadatas
        # logger.info(f"Processing: {path}") # Debug validation
        
        try:
            # Skip likely binary files based on extension if not caught by simple logic
            if path.endswith(('.pyc', '.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf', '.zip', '.tar', '.gz', '.db', '.sqlite')):
                return

            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
            
            # Atomic Chunking (Split by double newline/paragraphs)
            # For code, this might not be perfect, but it's a start. 
            # Could use more sophisticated splitters later.
            chunks = text.split("\n\n")
            
            file_chunks = 0
            # Relative source path for metadata
            rel_path = os.path.relpath(path, REPO_ROOT)
            
            for i, chunk in enumerate(chunks):
                chunk = chunk.strip()
                if len(chunk) < 50: continue # Skip noise/headers
                
                # ID: path_index
                chunk_id = f"{rel_path}_{i}"
                
                ids.append(chunk_id)
                documents.append(chunk)
                metadatas.append({"source": rel_path, "type": source_type, "index": i})
                
                file_chunks += 1
                total_chunks += 1
                
                # Batch procesing
                if len(ids) >= 100:
                    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
                    ids, documents, metadatas = [], [], []
                    
            if file_chunks > 0:
                doc_count += 1
                if doc_count % 50 == 0:
                    logger.info(f"[+] Processed {doc_count} files...")
                    
        except UnicodeDecodeError:
            pass # Skip binary files
        except Exception as e:
            logger.error(f"  [ERR] Failed {path}: {e}")

    # 1. Ingest External KB
    logger.info(">>> Scanning External KB...")
    if os.path.exists(KB_ROOT):
        for root, dirs, files in os.walk(KB_ROOT):
            for file in files:
                if file.endswith(".md") or file.endswith(".txt"):
                    process_file(os.path.join(root, file), "external")

    # 2. Ingest Internal Codebase
    logger.info(">>> Scanning Internal Codebase...")
    ignore_dirs = {'.git', 'node_modules', '.heiwa', 'kb', '__pycache__', 'venv', '.venv', 'dist', 'build', 'site-packages'}
    ignore_files = {'package-lock.json', 'yarn.lock', 'poetry.lock', 'hub.db'}
    
    for root, dirs, files in os.walk(REPO_ROOT):
        # Filter directories in-place
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.startswith('.')]
        
        for file in files:
            if file in ignore_files or file.startswith('.'):
                continue
                
            # Naive binary check: usually we want code/text files
            # Just try to process everything not explicitly ignored, 
            # and let the UnicodeDecodeError catch binaries.
            logger.info(f"Processing {file}") 
            process_file(os.path.join(root, file), "internal")

    # Final batch
    if ids:
        collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
    
    logger.info(f"--- INGEST COMPLETE. {doc_count} files, {total_chunks} chunks indexed. ---")

def query(text, n_results=5):
    """Returns top matches formatted as context string."""
    collection = get_collection()
    
    results = collection.query(
        query_texts=[text],
        n_results=n_results
    )
    
    context_block = ""
    
    if not results['documents']:
        return "No relevant context found."

    for i, doc in enumerate(results['documents'][0]):
        meta = results['metadatas'][0][i]
        source = meta.get("source", "unknown")
        context_block += f"\n--- SOURCE: {source} ---\n{doc}\n"
    
    return context_block

# CLI TRIGGER
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "ingest":
        ingest()
    else:
        # Test Query
        q = "how do i deploy to railway"
        if len(sys.argv) > 1:
            q = " ".join(sys.argv[1:])
            
        print(f"Query: {q}")
        print(query(q))
