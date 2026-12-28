
import os
import numpy as np
from dotenv import load_dotenv
from google import genai

load_dotenv()

# Initialize Gemini client
client = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY")
)

EMBED_MODEL = "gemini-embedding-001"


def generate_embeddings(texts):
    vectors = []

    for text in texts:
        result = client.models.embed_content(
            model=EMBED_MODEL,
            contents=text
        )

        vectors.append(result.embeddings[0].values)

    # Convert embeddings into NumPy array
    vectors = np.array(vectors, dtype="float32")

    # Normalize vectors
    vectors = vectors / np.linalg.norm(
        vectors,
        axis=1,
        keepdims=True
    )

    return vectors


if __name__ == "__main__":

    sample_texts = [
        "Customers can return products within 30 days.",
        "Refunds are processed after product inspection."
    ]

    embeddings = generate_embeddings(sample_texts)

    print("Number of embeddings:", len(embeddings))
    print("Embedding shape:", embeddings.shape)
    print("Vector norm:", np.linalg.norm(embeddings, axis=1))
