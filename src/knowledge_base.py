
from pathlib import Path

# Locate the policy documents
POLICY_DIR = Path(__file__).resolve().parent.parent / "knowledge_base" / "policies"


def load_documents():
    documents = []

    for file_path in POLICY_DIR.glob("*.md"):
        text = file_path.read_text(encoding="utf-8")

        documents.append({
            "source": file_path.name,
            "content": text
        })

    return documents


def create_chunks(documents, chunk_size=500, overlap=50):
    chunks = []

    for document in documents:
        text = document["content"]

        start = 0

        while start < len(text):
            end = start + chunk_size

            chunks.append({
                "source": document["source"],
                "content": text[start:end]
            })

            start += chunk_size - overlap

    return chunks


if __name__ == "__main__":
    docs = load_documents()
    chunks = create_chunks(docs)

    print("Documents loaded:", len(docs))
    print("Chunks created:", len(chunks))

    for i, chunk in enumerate(chunks, 1):
        print(f"\nChunk {i} | {chunk['source']}")
        print(chunk["content"])