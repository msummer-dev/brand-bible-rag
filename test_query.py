
import chromadb
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("docs")
results = collection.query(
    query_texts=["what cup sizes do you carry?"],
    n_results=3,
)
for i, (doc, meta) in enumerate(
    zip(results["documents"][0], results["metadatas"][0]), start=1
):
    print(f"--- result {i} ({meta['filename']}) ---")
    print(doc)
    print()
