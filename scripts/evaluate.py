from __future__ import annotations

import argparse
import time

from cloudmentor.config import CloudMentorConfig
from cloudmentor.generation import AnswerService
from cloudmentor.retrieval import RetrievalEngine

EVAL_QUERIES = [
    {
        "query": "What is the AWS shared responsibility model?",
        "expected_doc": "aws-shared-responsibility",
        "domain": "Security and Compliance",
    },
    {
        "query": "Which tools help with AWS budgets and cost analysis?",
        "expected_doc": "aws-billing-cost-management",
        "domain": "Billing, Pricing, and Support",
    },
    {
        "query": "Which CLF-C02 domain has the largest weighting?",
        "expected_doc": "aws-clf-c02-exam-guide",
        "domain": "All Domains",
    },
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a transparent local CloudMentor AI evaluation.")
    parser.add_argument("--sample", action="store_true", help="Evaluate against bundled sample data.")
    parser.add_argument("--mock", action="store_true", help="Use deterministic mock model behavior.")
    args = parser.parse_args()

    config = CloudMentorConfig.from_env()
    if args.mock:
        config.model_provider = "mock"
    retriever = RetrievalEngine.from_config(config)
    hits_at_k = 0
    latencies: list[float] = []
    for item in EVAL_QUERIES:
        start = time.perf_counter()
        hits = retriever.search(item["query"], domain=item["domain"])
        elapsed = time.perf_counter() - start
        latencies.append(elapsed)
        found = any(hit.doc_id == item["expected_doc"] for hit in hits)
        hits_at_k += int(found)
        print(f"{'PASS' if found else 'FAIL'} retrieval: {item['query']} -> {[hit.doc_id for hit in hits]}")

    answer_service = AnswerService(config)
    unsupported = answer_service.answer("How do I bake sourdough bread?", domain="All Domains")
    unsupported_ok = unsupported.insufficient_evidence
    print(f"{'PASS' if unsupported_ok else 'FAIL'} unsupported-question handling")
    recall = hits_at_k / len(EVAL_QUERIES)
    average_latency = sum(latencies) / len(latencies)
    print(f"Recall@{config.retrieval_top_k}: {recall:.2f}")
    print(f"Average retrieval latency seconds: {average_latency:.4f}")
    print("Groundedness rubric: manually verify each answer cites retrieved AWS evidence and marks unsupported questions.")
    if recall < 0.67 or not unsupported_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
