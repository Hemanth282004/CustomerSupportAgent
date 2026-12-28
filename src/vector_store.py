
import faiss
import numpy as np

from src.knowledge_base import load_documents, create_chunks
from src.embeddings import generate_embeddings


class PolicyVectorStore:

    def __init__(self):
        self.index = None
        self.chunks = []

    def build_index(self):

        # Load and split policy documents
        documents = load_documents()
        self.chunks = create_chunks(documents)

        # Generate embeddings
        texts = [chunk["content"] for chunk in self.chunks]
        vectors = generate_embeddings(texts)

        # Create FAISS index
        dimension = vectors.shape[1]
        self.index = faiss.IndexFlatIP(dimension)

        # Store embeddings
        self.index.add(vectors)

        print("FAISS index created.")
        print("Total vectors:", self.index.ntotal)

    def search(self, query, top_k=2):

        # Generate query embedding
        query_vector = generate_embeddings([query])

        # Search FAISS
        scores, indices = self.index.search(
            query_vector,
            top_k
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):

            if idx == -1:
                continue

            results.append({
                "source": self.chunks[idx]["source"],
                "content": self.chunks[idx]["content"],
                "score": float(score)
            })

        return results


if __name__ == "__main__":

    store = PolicyVectorStore()
    store.build_index()

    question = "How many days do I have to return a product?"

    results = store.search(question)

    print("\nCustomer question:", question)

    for result in results:
        print("\nSource:", result["source"])
        print("Similarity:", round(result["score"], 4))
        print("Content:", result["content"])
