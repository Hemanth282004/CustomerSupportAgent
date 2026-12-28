import os
import json
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from ragas import SingleTurnSample
from ragas.llms import llm_factory
from ragas.embeddings import GoogleEmbeddings
from ragas.metrics.collections import Faithfulness, AnswerRelevancy

from src.embeddings import EMBED_MODEL
from src.support_agent import support_graph

load_dotenv()

# Gemini configuration
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

evaluator_llm = llm_factory(
    "gemini-3.5-flash-lite",
    provider="google",
    client=client
)

evaluator_embeddings = GoogleEmbeddings(
    client=client,
    model=EMBED_MODEL
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
GOLDENS_PATH = PROJECT_ROOT / "evaluation" / "goldens.json"


def load_goldens():
    with open(GOLDENS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)



def main():
    goldens = load_goldens()

    selected = [
        item for item in goldens
        if item["id"] == "G007"
    ]

    results = []
    print("Selected cases:", [item["id"] for item in selected])
    for item in selected:
        print(f"\nEvaluating {item['id']}: {item['category']}")

        result = support_graph.invoke({
            "customer_id": "CUST001",
            "customer_message": item["input"]
        })
        print("\nDEBUG RESULT:", result)
        print("DEBUG KEYS:", list(result.keys()))

        context = result.get("context", "")
        response = result.get("response", "")

        if not response:
            print(f"Skipping {item['id']}: Missing response")
            print("Available result keys:", list(result.keys()))
            continue

        sample = SingleTurnSample(
            user_input=item["input"],
            response=response,
            retrieved_contexts=[context] if context else []
        )

        results.append((item, sample))

    if not results:
        print("\nNo valid samples available.")
        return

    faithfulness_metric = Faithfulness(llm=evaluator_llm)

    answer_relevancy_metric = AnswerRelevancy(
        llm=evaluator_llm,
        embeddings=evaluator_embeddings
    )

    faithfulness_scores = []
    relevancy_scores = []

    for item, sample in results:
        print(f"\nQuestion: {sample.user_input}")
        print(f"Response: {sample.response}")

        # Faithfulness requires retrieved context
        if sample.retrieved_contexts:
            faithfulness = faithfulness_metric.score(
                user_input=sample.user_input,
                response=sample.response,
                retrieved_contexts=sample.retrieved_contexts
            )

            faithfulness_value = faithfulness.value
            faithfulness_scores.append(faithfulness_value)

            print(f"Faithfulness: {faithfulness_value:.3f}")
        else:
            print("Faithfulness: N/A (No retrieved context)")

        # Answer relevancy can be evaluated independently
        relevancy = answer_relevancy_metric.score(
            user_input=sample.user_input,
            response=sample.response
        )

        relevancy_value = relevancy.value
        relevancy_scores.append(relevancy_value)

        print(f"Answer Relevancy: {relevancy_value:.3f}")

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total evaluated: {len(results)}")
    print(f"Faithfulness evaluated: {len(faithfulness_scores)}")
    print(f"Relevancy evaluated: {len(relevancy_scores)}")

    if faithfulness_scores:
        print(
            f"Average Faithfulness: "
            f"{sum(faithfulness_scores) / len(faithfulness_scores):.3f}"
        )

    if relevancy_scores:
        print(
            f"Average Answer Relevancy: "
            f"{sum(relevancy_scores) / len(relevancy_scores):.3f}"
        )


if __name__ == "__main__":
    main()
