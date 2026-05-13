import chromadb
from chromadb.utils import embedding_functions
from config import CHROMA_DB_PATH
from utils import get_logger, ensure_dir

logger = get_logger(__name__)

# Collection name — all PDF chunks go here
COLLECTION_NAME = "student_notes"


# ── Connect to ChromaDB ───────────────────────
def get_chroma_client():
    """
    Creates and returns a persistent ChromaDB client.
    Data is saved to disk at CHROMA_DB_PATH.
    """
    ensure_dir(CHROMA_DB_PATH)

    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    logger.info(f"ChromaDB connected at: {CHROMA_DB_PATH}")
    return client


# ── Get or Create Collection ──────────────────
def get_collection():
    """
    Gets existing collection or creates a new one.
    Uses sentence-transformers for free local embeddings.
    """
    client = get_chroma_client()

    # Use free local embedding model
    embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"}
    )

    logger.info(f"Collection '{COLLECTION_NAME}' ready")
    return collection


# ── Store Chunks ──────────────────────────────
def store_chunks(chunks: list[str], doc_name: str):
    """
    Converts text chunks to embeddings and stores
    them in ChromaDB.

    Args:
        chunks:   List of text chunks from PDF
        doc_name: Name of the source document
    """
    collection = get_collection()

    # Build unique IDs for each chunk
    ids = [f"{doc_name}_chunk_{i}" for i in range(len(chunks))]

    # Metadata tells us which document each chunk came from
    metadatas = [{"source": doc_name, "chunk_index": i}
                 for i in range(len(chunks))]

    collection.add(
        documents=chunks,
        ids=ids,
        metadatas=metadatas
    )

    logger.info(f"Stored {len(chunks)} chunks from '{doc_name}'")


# ── Search Similar Chunks ─────────────────────
def search_chunks(query: str, top_k: int = 5) -> list[str]:
    """
    Finds the most relevant chunks for a given query.

    Args:
        query: Student's question
        top_k: Number of chunks to return

    Returns:
        List of relevant text chunks
    """
    collection = get_collection()

    results = collection.query(
        query_texts=[query],
        n_results=top_k
    )

    # Extract just the text from results
    chunks = results["documents"][0]
    logger.info(f"Found {len(chunks)} relevant chunks for query")
    return chunks


# ── Delete Document Chunks ────────────────────
def delete_document(doc_name: str):
    """
    Removes all chunks belonging to a document.
    Useful when student re-uploads an updated PDF.
    """
    collection = get_collection()

    collection.delete(
        where={"source": doc_name}
    )

    logger.info(f"Deleted all chunks for '{doc_name}'")


if __name__ == "__main__":
    # Quick test
    logger.info("Testing ChromaDB...")

    # Test store
    test_chunks = [
        "Photosynthesis is the process by which plants make food using sunlight.",
        "Mitochondria is the powerhouse of the cell.",
        "Newton's first law states that an object stays at rest unless acted upon."
    ]
    store_chunks(test_chunks, "test_doc")

    # Test search
    results = search_chunks("How do plants make food?", top_k=2)
    logger.info(f"Search results: {results}")

    print("\nChromaDB test passed ✓")