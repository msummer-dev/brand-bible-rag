"""Cut every file in docs/ into chunks and save them in a Chroma collection.

Run from the ragproject folder:
    python ingest.py
"""
from pathlib import Path

import chromadb

DOCS_DIR = Path("./docs")
CHUNK_SIZE = 500  # characters per chunk
OVERLAP = 50  # characters shared with the previous chunk


def chunk_text(text):
    """Split text into CHUNK_SIZE pieces, each overlapping the one before it."""
    chunks = []
    current = ""
    for line in text.splitlines(keepends=True):
        if line.startswith("#") and current.strip():
            chunks.append(current.strip())
            current = ""
        current+=line
    if current.strip():
        chunks.append(current.strip())
    return chunks

def main():
    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_or_create_collection("docs")

    files = sorted(p for p in DOCS_DIR.iterdir() if p.is_file() and not p.name.startswith("."))
    for path in files:
        chunks = chunk_text(path.read_text(encoding="utf-8"))

        # Remove this file's old chunks so re-running doesn't leave stale copies.
        collection.delete(where={"filename": path.name})
        if chunks:
            collection.add(
                ids=[f"{path.name}-{i}" for i in range(len(chunks))],
                documents=chunks,
                metadatas=[{"filename": path.name} for _ in chunks],
            )
        print(f"{path.name}: {len(chunks)} chunks")

    print(f"Collection now holds {collection.count()} chunks.")


if __name__ == "__main__":
    main()
