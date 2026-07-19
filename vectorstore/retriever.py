import chromadb
from chromadb.utils import embedding_functions

# ==============================
# Configuration
# ==============================

CHROMA_DB_PATH = "vectorstore/chroma_db"
COLLECTION_NAME = "credit_risk_knowledge"

# ==============================
# Load ChromaDB
# ==============================

client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

collection = client.get_collection(
    name=COLLECTION_NAME,
    embedding_function=embedding_function
)


# ==============================
# Retriever
# ==============================

def retrieve(query: str, n_results: int = 5):

    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )

    retrieved_chunks = []

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]
    
    for document, metadata, distance in zip(documents, metadatas, distances):
        retrieved_chunks.append({
        "source": metadata["source"],
        "chunk": metadata["chunk"],
        "content": document,
        "distance": distance
    })

    return retrieved_chunks


# ==============================
# Test
# ==============================

if __name__ == "__main__":

    query = input("Enter your question: ")

    results = retrieve(query)

    print("\n" + "=" * 60)

    for i, result in enumerate(results, start=1):

        print(f"\nResult {i}")
        print(f"Source : {result['source']}")
        print(f"Chunk  : {result['chunk']}")
        print("-" * 60)
        print(result["content"])