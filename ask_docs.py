
import chromadb

import os
import sys
from pathlib import Path

import anthropic

ENV_FILE = Path(__file__).resolve().parent.parent / "platform" / ".env.local"
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection("docs")


def load_api_key():
    """Read ANTHROPIC_API_KEY from ENV_FILE, unless it's already set."""
    if os.environ.get("ANTHROPIC_API_KEY") or not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text().splitlines():
        name, _, value = line.strip().removeprefix("export ").partition("=")
        if name.strip() == "ANTHROPIC_API_KEY" and value.strip():
            os.environ["ANTHROPIC_API_KEY"] = value.strip().strip("'\"")
            return
        

load_api_key()

client = anthropic.Anthropic()

def ask(question):

    results = collection.query(
        query_texts=[question],
        n_results=5,
    )

    sources = []

    context = ""
    for i, (doc, meta) in enumerate(
        zip(results["documents"][0], results["metadatas"][0]), start=1):
        context += f"--- [{i}] ({meta['filename']}) ---\n" 
        context += doc + "\n\n"
        sources.append({"id": i, "title": doc.splitlines()[0].lstrip("# ")})

    prompt = f"""Answer using only the sources below.
    Cite sources like [1] after each fact.
    If the answer isn't in the sources, say "I don't know".

    Sources:
    {context}

    Question:
    {question}

    """

    with client.beta.messages.stream(
        model="claude-haiku-5-5",
        max_tokens=1024,
        # If a safety check declines the request, retry on a fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": prompt}],
    ) as stream:

        message = stream.get_final_message()

        for block in message.content:
            if block.type == "text":
                return block.text, sources
        


if __name__ == "__main__":
    question = input("Ask a question: ")
    answer, sources = ask(question)
    print(answer)
    print(sources)