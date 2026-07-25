from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass

from cloudmentor.models import QuizQuestion, QuizResult
from cloudmentor.retrieval import RetrievalEngine


@dataclass(slots=True)
class QuizEngine:
    retriever: RetrievalEngine

    def generate_question(
        self,
        *,
        domain: str = "All Domains",
        difficulty: str = "Beginner",
        topic_hint: str = "",
    ) -> QuizQuestion:
        query = topic_hint or _default_query_for_domain(domain)
        hits = self.retriever.search(query, domain=domain, top_k=3, threshold=0.0)
        if not hits:
            return _fallback_question(domain, difficulty)
        hit = hits[0]
        seed = int(hashlib.sha256(f"{hit.doc_id}:{difficulty}:{query}".encode()).hexdigest(), 16)
        rng = random.Random(seed)
        templates = [_shared_responsibility_question, _billing_question, _domain_question, _services_question]
        question = rng.choice(templates)(hit.domain, difficulty)
        question.source_doc_ids = [item.doc_id for item in hits]
        question.topic = hit.topic
        return question

    def grade(self, question: QuizQuestion, selected_option: str) -> QuizResult:
        selected = selected_option.strip().upper()
        correct = selected == question.correct_option
        return QuizResult(
            question_id=question.question_id,
            selected_option=selected,
            correct_option=question.correct_option,
            is_correct=correct,
            explanation=question.explanation,
            domain=question.domain,
            topic=question.topic,
        )


def _default_query_for_domain(domain: str) -> str:
    if domain == "Security and Compliance":
        return "shared responsibility security compliance IAM"
    if domain == "Billing, Pricing, and Support":
        return "billing pricing support budgets cost explorer"
    if domain == "Cloud Technology and Services":
        return "in-scope services well architected compute storage databases"
    return "cloud concepts AWS value proposition exam domains"


def _fallback_question(domain: str, difficulty: str) -> QuizQuestion:
    return QuizQuestion(
        question_id="fallback-cloud-concepts",
        question="Which statement best describes the AWS Cloud value proposition?",
        options={
            "A": "Large upfront hardware purchases are always required.",
            "B": "Resources can be provisioned on demand with pay-as-you-go pricing.",
            "C": "Customers no longer have any security responsibilities.",
            "D": "All AWS Support plans include identical technical response times.",
        },
        correct_option="B",
        explanation=(
            "Public AWS overview material describes cloud computing as on-demand access to IT "
            "resources with pay-as-you-go pricing, reducing the need for large upfront hardware investment."
        ),
        domain=domain if domain != "All Domains" else "Cloud Concepts",
        topic="Cloud value proposition",
        difficulty=difficulty,
        source_doc_ids=["aws-overview-cloud-computing"],
    )


def _shared_responsibility_question(domain: str, difficulty: str) -> QuizQuestion:
    return QuizQuestion(
        question_id="shared-responsibility-001",
        question="In the AWS shared responsibility model, which responsibility commonly belongs to the customer?",
        options={
            "A": "Maintaining physical facilities for AWS Regions.",
            "B": "Protecting the hardware infrastructure that runs AWS services.",
            "C": "Configuring identity, access, and customer data protections for selected services.",
            "D": "Operating the virtualization layer for managed AWS infrastructure.",
        },
        correct_option="C",
        explanation=(
            "AWS is responsible for security of the cloud. Customers are responsible for security in "
            "the cloud, including data, identity, access, and configuration choices that depend on services used."
        ),
        domain="Security and Compliance" if domain == "All Domains" else domain,
        topic="Shared responsibility model",
        difficulty=difficulty,
    )


def _billing_question(domain: str, difficulty: str) -> QuizQuestion:
    return QuizQuestion(
        question_id="billing-cost-001",
        question="Which AWS tool is commonly used to set spending alerts for planned usage?",
        options={
            "A": "AWS Budgets",
            "B": "AWS CloudTrail",
            "C": "AWS IAM Access Analyzer",
            "D": "Amazon Route 53",
        },
        correct_option="A",
        explanation=(
            "CLF-C02 billing objectives include understanding AWS Budgets and AWS Cost Explorer. "
            "AWS Budgets is used to define budget thresholds and receive alerts."
        ),
        domain="Billing, Pricing, and Support" if domain == "All Domains" else domain,
        topic="Billing and cost management",
        difficulty=difficulty,
    )


def _domain_question(domain: str, difficulty: str) -> QuizQuestion:
    return QuizQuestion(
        question_id="clf-domain-001",
        question="Which CLF-C02 content domain has the largest scored weighting in the public exam guide?",
        options={
            "A": "Cloud Concepts",
            "B": "Security and Compliance",
            "C": "Cloud Technology and Services",
            "D": "Billing, Pricing, and Support",
        },
        correct_option="C",
        explanation=(
            "The public CLF-C02 exam guide lists Cloud Technology and Services at 34 percent, "
            "which is the largest of the four scored domain weightings."
        ),
        domain="Cloud Concepts" if domain == "All Domains" else domain,
        topic="CLF-C02 exam domains",
        difficulty=difficulty,
    )


def _services_question(domain: str, difficulty: str) -> QuizQuestion:
    return QuizQuestion(
        question_id="services-scope-001",
        question="How should learners treat the CLF-C02 in-scope AWS services list?",
        options={
            "A": "As a non-exhaustive official guide that can change over time.",
            "B": "As a complete list of every scored exam answer.",
            "C": "As leaked exam content.",
            "D": "As a replacement for all AWS documentation.",
        },
        correct_option="A",
        explanation=(
            "The public exam guide frames the in-scope AWS services list as non-exhaustive and subject to change."
        ),
        domain="Cloud Technology and Services" if domain == "All Domains" else domain,
        topic="In-scope services",
        difficulty=difficulty,
    )
