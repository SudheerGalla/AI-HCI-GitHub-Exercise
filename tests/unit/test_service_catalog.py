from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cloudmentor.config import CloudMentorConfig
from cloudmentor.generation import AnswerService
from cloudmentor.retrieval.indexer import build_index

EXPECTED_IN_SCOPE_SERVICES = [
    "Amazon Athena",
    "Amazon EMR",
    "AWS Glue",
    "Amazon Kinesis",
    "Amazon OpenSearch Service",
    "Amazon QuickSight",
    "Amazon Redshift",
    "Amazon EventBridge",
    "Amazon Simple Notification Service",
    "Amazon SNS",
    "Amazon Simple Queue Service",
    "Amazon SQS",
    "AWS Step Functions",
    "Amazon Connect",
    "Amazon Simple Email Service",
    "Amazon SES",
    "AWS Budgets",
    "AWS Cost and Usage Reports",
    "AWS Cost Explorer",
    "AWS Marketplace",
    "AWS Batch",
    "Amazon EC2",
    "AWS Elastic Beanstalk",
    "Amazon Lightsail",
    "AWS Outposts",
    "Amazon Elastic Container Registry",
    "Amazon ECR",
    "Amazon Elastic Container Service",
    "Amazon ECS",
    "Amazon Elastic Kubernetes Service",
    "Amazon EKS",
    "AWS Support",
    "Amazon Aurora",
    "Amazon DocumentDB",
    "Amazon DynamoDB",
    "Amazon ElastiCache",
    "Amazon Neptune",
    "Amazon RDS",
    "AWS Command Line Interface",
    "AWS CLI",
    "AWS CodeBuild",
    "AWS CodePipeline",
    "AWS X-Ray",
    "Amazon AppStream 2.0",
    "Amazon WorkSpaces",
    "Amazon WorkSpaces Secure Browser",
    "AWS Amplify",
    "AWS AppSync",
    "AWS IoT Core",
    "Amazon Comprehend",
    "Amazon Kendra",
    "Amazon Lex",
    "Amazon Polly",
    "Amazon Q",
    "Amazon Rekognition",
    "Amazon SageMaker AI",
    "Amazon Textract",
    "Amazon Transcribe",
    "Amazon Translate",
    "AWS Auto Scaling",
    "AWS CloudFormation",
    "AWS CloudTrail",
    "Amazon CloudWatch",
    "AWS Compute Optimizer",
    "AWS Config",
    "AWS Control Tower",
    "AWS Health Dashboard",
    "AWS License Manager",
    "AWS Management Console",
    "AWS Organizations",
    "AWS Service Catalog",
    "Service Quotas",
    "AWS Systems Manager",
    "AWS Trusted Advisor",
    "AWS Well-Architected Tool",
    "AWS Application Discovery Service",
    "AWS Application Migration Service",
    "AWS Database Migration Service",
    "AWS DMS",
    "Migration Evaluator",
    "AWS Migration Hub",
    "AWS Schema Conversion Tool",
    "AWS SCT",
    "AWS Snow Family",
    "Amazon API Gateway",
    "Amazon CloudFront",
    "AWS Direct Connect",
    "AWS Global Accelerator",
    "AWS PrivateLink",
    "Amazon Route 53",
    "AWS Transit Gateway",
    "Amazon VPC",
    "AWS VPN",
    "AWS Site-to-Site VPN",
    "AWS Client VPN",
    "AWS Artifact",
    "AWS Audit Manager",
    "AWS Certificate Manager",
    "ACM",
    "AWS CloudHSM",
    "Amazon Cognito",
    "Amazon Detective",
    "AWS Directory Service",
    "AWS Firewall Manager",
    "Amazon GuardDuty",
    "AWS Identity and Access Management",
    "IAM",
    "AWS IAM Identity Center",
    "Amazon Inspector",
    "AWS Key Management Service",
    "AWS KMS",
    "Amazon Macie",
    "AWS Resource Access Manager",
    "AWS RAM",
    "AWS Secrets Manager",
    "AWS Security Hub",
    "AWS Shield",
    "AWS WAF",
    "AWS Fargate",
    "AWS Lambda",
    "AWS Backup",
    "Amazon Elastic Block Store",
    "Amazon EBS",
    "Amazon Elastic File System",
    "Amazon EFS",
    "AWS Elastic Disaster Recovery",
    "Amazon FSx",
    "Amazon S3",
    "Amazon S3 Glacier",
    "AWS Storage Gateway",
]

EXPECTED_AI_GENAI_TERMS = [
    "Amazon Bedrock",
    "foundation models",
    "Retrieval Augmented Generation",
    "RAG",
    "Knowledge Bases",
    "Agents",
    "Guardrails",
    "contextual grounding checks",
    "Amazon Q Developer",
    "Amazon Q Business",
    "Amazon SageMaker AI",
    "Amazon Kendra",
    "Amazon Comprehend",
    "Amazon Lex",
    "Amazon Polly",
    "Amazon Rekognition",
    "Amazon Textract",
    "Amazon Transcribe",
    "Amazon Translate",
]


class ServiceCatalogTests(unittest.TestCase):
    def test_service_catalog_includes_official_in_scope_service_names(self) -> None:
        catalog_path = Path("data/sample/aws_clf_c02_in_scope_services.json")
        records = json.loads(catalog_path.read_text(encoding="utf-8"))
        combined = "\n".join(record["content"] for record in records)

        missing = [service for service in EXPECTED_IN_SCOPE_SERVICES if service not in combined]
        self.assertEqual(missing, [])

    def test_ai_genai_catalog_includes_current_aws_ai_topics(self) -> None:
        catalog_path = Path("data/sample/aws_ai_ml_and_genai_services.json")
        records = json.loads(catalog_path.read_text(encoding="utf-8"))
        combined = "\n".join(record["content"] for record in records)

        missing = [term for term in EXPECTED_AI_GENAI_TERMS if term not in combined]
        self.assertEqual(missing, [])

    def test_representative_service_questions_are_grounded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path.cwd()
            env = {
                "CLOUDMENTOR_SAMPLE_DIR": str(root / "data/sample"),
                "CLOUDMENTOR_PROCESSED_DIR": str(Path(tmp) / "processed"),
                "CLOUDMENTOR_DB_PATH": str(Path(tmp) / "app.sqlite"),
                "CLOUDMENTOR_CHUNKS_PATH": str(Path(tmp) / "chunks.json"),
                "CLOUDMENTOR_VECTORS_PATH": str(Path(tmp) / "vectors.json"),
                "CLOUDMENTOR_INDEX_PATH": str(Path(tmp) / "faiss.index"),
                "CLOUDMENTOR_MODEL_PROVIDER": "mock",
            }
            with patch.dict(os.environ, env, clear=False):
                config = CloudMentorConfig.from_env(root)
                build_index(config, source_paths=[config.sample_dir], prefer_sentence_transformers=False)
                service = AnswerService(config)

                expectations = {
                    "What is Amazon Kendra?": "intelligent enterprise search",
                    "What is AWS WAF?": "common web exploits",
                    "What is AWS Step Functions?": "multi-step workflows",
                    "What is Amazon EBS?": "block storage volumes",
                    "What is AWS Snow Family?": "physical devices",
                    "What is Amazon Route 53?": "DNS",
                    "What is Amazon Bedrock?": "generative AI applications",
                    "What is RAG in AWS?": "Retrieval Augmented Generation",
                    "What are Amazon Bedrock Guardrails?": "evaluating user inputs",
                    "What is Amazon Q Developer?": "inline code completions",
                    "What is Amazon SageMaker AI?": "building, training, and deploying ML models",
                    "Is Amazon Bedrock included in CLF-C02?": "not listed on that CLF-C02",
                    "What are the AI services AWS offers?": "AWS offers AI, ML, and generative AI services",
                }
                expected_first_citations = {
                    "What is Amazon Bedrock?": "Amazon Bedrock Overview",
                    "What is RAG in AWS?": "Amazon Bedrock Knowledge Bases and RAG",
                    "What are Amazon Bedrock Guardrails?": "Amazon Bedrock Guardrails",
                    "What is Amazon Q Developer?": "Amazon Q Developer and Amazon Q Business Overview",
                    "What is Amazon SageMaker AI?": "Amazon SageMaker AI Overview",
                    "Is Amazon Bedrock included in CLF-C02?": "AWS AI and Generative AI Exam Context",
                    "What are the AI services AWS offers?": "AWS Managed AI and ML Services",
                }
                for question, expected_text in expectations.items():
                    with self.subTest(question=question):
                        answer = service.answer(question)
                        self.assertFalse(answer.insufficient_evidence)
                        self.assertIn(expected_text, answer.answer)
                        if question in expected_first_citations:
                            self.assertEqual(
                                answer.citations[0]["title"], expected_first_citations[question]
                            )
                        if question == "Is Amazon Bedrock included in CLF-C02?":
                            self.assertNotIn("Amazon Q Developer", answer.answer)
                        if question == "What are the AI services AWS offers?":
                            self.assertIn("Amazon Bedrock", answer.answer)
                            self.assertIn("Amazon Q", answer.answer)
                            self.assertNotIn("Management and Governance", answer.answer)


if __name__ == "__main__":
    unittest.main()
