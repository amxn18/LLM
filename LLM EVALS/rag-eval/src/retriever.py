
import re
from pathlib import Path

from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


# Configuration
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "chroma_store"

load_dotenv(BASE_DIR / ".env")

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
RETRIEVER_K = 5


# Load transcripts
def load_transcripts():
    docs = []

    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Data directory not found: {DATA_DIR}")

    transcript_files = list(DATA_DIR.glob("*.vtt"))

    if not transcript_files:
        raise FileNotFoundError(f"No .vtt transcript files found in: {DATA_DIR}")

    for path in transcript_files:
        lines = []
        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line or line == "WEBVTT" or "-->" in line: continue
                lines.append(line)

        text = " ".join(lines).strip()
        match = re.search(r"Session[ _]*(\d+)", path.stem, re.IGNORECASE)

        if not match:
            print(f"Skipping file: {path.name} (Session ID missing)")
            continue

        if not text:
            print(f"Skipping empty transcript: {path.name}")
            continue

        session = match.group(1)
        docs.append(Document(page_content=text, metadata={"session": session, "source": path.name}))

    print(f"Transcripts loaded: {len(docs)}")
    return docs


# Load embedding model
def load_embeddings():
    print("Loading embedding model...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    print("Embedding model loaded successfully.")
    return embeddings


# Create or load ChromaDB
def load_store():
    embeddings = load_embeddings()

    if DB_DIR.exists():
        print(f"Loading existing ChromaDB: {DB_DIR}")
        return Chroma(persist_directory=str(DB_DIR), embedding_function=embeddings)

    docs = load_transcripts()

    if not docs:
        raise ValueError("No valid documents found. Check your VTT files and filenames.")

    print("Splitting documents into chunks...")
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    chunks = splitter.split_documents(docs)

    print(f"Chunks generated: {len(chunks)}")

    if not chunks:
        raise ValueError("No chunks generated from the transcripts.")

    print("Creating ChromaDB...")
    vector_store = Chroma.from_documents(documents=chunks, embedding=embeddings, persist_directory=str(DB_DIR))
    print("ChromaDB created successfully.")

    return vector_store


# Build retriever
def build_retriever():
    return load_store().as_retriever(search_kwargs={"k": RETRIEVER_K})


# Test retrieval
if __name__ == "__main__":
    print("\nStarting RAG retriever...\n")

    retriever = build_retriever()
    query = "What is regression testing?"
    results = retriever.invoke(query)

    print(f"\nQuery: {query}\n")

    if not results:
        print("No relevant documents found.")

    for i, doc in enumerate(results, start=1):
        print(f"Result {i}")
        print(f"Session: {doc.metadata.get('session', 'Unknown')}")
        print(f"Source: {doc.metadata.get('source', 'Unknown')}")
        print(f"Content: {doc.page_content[:200]}...")
        print("-" * 80)
