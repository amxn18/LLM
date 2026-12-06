
import re
import shutil
from pathlib import Path

from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "chroma_store"

load_dotenv(BASE_DIR / ".env")

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
RETRIEVER_K = 3


def load_transcripts():
    docs = []
    files = sorted(DATA_DIR.glob("*.vtt"))

    if not files:
        raise FileNotFoundError(f"No VTT files found in {DATA_DIR}")

    for path in files:
        with open(path, encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip() and not line.startswith("WEBVTT") and "-->" not in line]

        text = " ".join(lines).strip()
        match = re.search(r"Session[ _]*(\d+)", path.stem, re.IGNORECASE)

        if not match or not text:
            continue

        docs.append(Document(page_content=text, metadata={"session": match.group(1), "source": path.name}))

    if not docs:
        raise ValueError("No valid transcripts found.")

    print(f"Transcripts loaded: {len(docs)}")
    return docs


def load_embeddings():
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def load_store(rebuild=False):
    embeddings = load_embeddings()

    if rebuild and DB_DIR.exists():
        shutil.rmtree(DB_DIR)

    if DB_DIR.exists() and any(DB_DIR.iterdir()):
        print(f"Loading ChromaDB: {DB_DIR}")
        return Chroma(persist_directory=str(DB_DIR), embedding_function=embeddings)

    docs = load_transcripts()

    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    chunks = splitter.split_documents(docs)

    if not chunks:
        raise ValueError("No chunks generated.")

    print(f"Creating ChromaDB with {len(chunks)} chunks...")

    return Chroma.from_documents(documents=chunks, embedding=embeddings, persist_directory=str(DB_DIR))


def build_retriever(rebuild=False):
    return load_store(rebuild=rebuild).as_retriever(search_kwargs={"k": RETRIEVER_K})


if __name__ == "__main__":
    retriever = build_retriever()
    query = "What is regression testing?"
    results = retriever.invoke(query)

    for i, doc in enumerate(results, 1):
        print(f"\nResult {i} | Session: {doc.metadata.get('session')} | Source: {doc.metadata.get('source')}")
        print(doc.page_content[:200])
