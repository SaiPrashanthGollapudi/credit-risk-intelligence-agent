from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# ==============================
# Configuration
# ==============================

PDF_FOLDER = Path("data/knowledge/pdfs")
CHROMA_DB_PATH = "vectorstore/chroma_db"
COLLECTION_NAME = "credit_risk_knowledge"

# ==============================
# ChromaDB Client
# ==============================

client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# Delete old collection if it exists
try:
    client.delete_collection(COLLECTION_NAME)
except:
    pass

collection = client.create_collection(
    name=COLLECTION_NAME,
    embedding_function=embedding_function
)

# ==============================
# Text Splitter
# ==============================

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)

# ==============================
# Read PDFs
# ==============================

doc_count = 0
chunk_count = 0

for pdf_file in PDF_FOLDER.glob("*.pdf"):

    print(f"\nProcessing: {pdf_file.name}")

    reader = PdfReader(pdf_file)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    chunks = text_splitter.split_text(text)

    ids = []
    documents = []
    metadatas = []

    for i, chunk in enumerate(chunks):

        ids.append(f"{pdf_file.stem}_{i}")

        documents.append(chunk)

        metadatas.append({
            "source": pdf_file.name,
            "chunk": i
        })

    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )

    doc_count += 1
    chunk_count += len(chunks)

    print(f"  Chunks created: {len(chunks)}")

print("\n==============================")
print("Vector DB Created Successfully")
print("==============================")
print(f"Documents : {doc_count}")
print(f"Total Chunks : {chunk_count}")