# CloudMentor AI

CloudMentor AI is a local Retrieval-Augmented Generation learning assistant for AWS Certified Cloud Practitioner CLF-C02 study. It answers questions from a curated local knowledge base, shows retrieved sources, generates original practice quizzes, explains answers, stores local progress in SQLite, and exposes the workflow through a browser interface.

The bundled sample data exists so the app and tests run without network access. It includes summary-level coverage of the official CLF-C02 in-scope service list, plus current AWS AI/ML and generative-AI study context for services and concepts such as Amazon Q, Amazon SageMaker AI, Amazon Kendra, Amazon Bedrock, Knowledge Bases, Agents, Guardrails, and Retrieval Augmented Generation (RAG). It is not a replacement for the full AWS documentation and does not contain official AWS exam questions.

## Features

- Local RAG pipeline for JSON, Markdown, text, PDF, and optional HTML sources.
- Configurable chunking, metadata preservation, embeddings, and persisted vector metadata.
- Sentence Transformers and FAISS support when installed.
- Deterministic hash embeddings and mock LLM mode for tests and demonstrations.
- Model provider options for deterministic mock mode, no-token local Ollama, local llama.cpp, Hugging Face, OpenAI, Google Gemini, and xAI Grok.
- Gradio Blocks UI when Gradio is installed.
- Built-in stdlib browser UI fallback when Gradio is unavailable.
- Practice quiz generation, answer explanations, score tracking, weak-topic summary, and feedback capture.
- SQLite persistence for learner profile, sessions, messages, quiz attempts, responses, scores, feedback, and settings.
- Privacy warning and credential-like input protection.

## Architecture

```mermaid
flowchart LR
    Sources[AWS source records] --> Ingestion[Ingestion and chunking]
    Ingestion --> Embeddings[Embeddings]
    Embeddings --> Index[FAISS or JSON vector index]
    User[Browser UI] --> App[CloudMentorApplication]
    App --> Retriever[RetrievalEngine]
    Retriever --> Index
    App --> Generator[Mock, Ollama, llama.cpp, Hugging Face, OpenAI, Gemini, or xAI provider]
    App --> Quiz[QuizEngine]
    App --> SQLite[(SQLite progress store)]
    Retriever --> Generator
```

Core code lives under `src/cloudmentor/`:

- `config.py`: environment-based configuration.
- `ingestion/`: source loading, cleaning, validation, and chunking.
- `retrieval/`: embeddings, index building, and search.
- `generation/`: prompt construction and model-provider abstraction.
- `quiz/`: generated practice questions and scoring.
- `progress/`: SQLite schema and persistence.
- `security/`: limits, escaping, and secret-like value detection.
- `ui/`: Gradio UI and local fallback server.

## Prerequisites

- Python 3.11 or newer.
- Optional for full RAG stack: Gradio, Sentence Transformers, FAISS CPU, PyMuPDF, Beautiful Soup.
- Optional no-token local LLM: Ollama or llama.cpp with a local model such as Qwen3-4B, Llama, Mistral, or another suitable quantized model your machine can run.
- Optional hosted LLM API: Hugging Face, OpenAI, Google Gemini, or xAI API key if you choose a hosted provider.

CloudMentor AI does not require Hugging Face, OpenAI, Gemini, xAI, AWS credentials, paid APIs, or AWS cloud resources in default local/mock mode. Hosted LLM APIs require your own provider API key and may require billing or have changing free-tier limits.

## Installation

Recommended with Python 3.11:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If heavy packages are unavailable, the deterministic mock mode and stdlib web UI still run with the standard library:

```bash
PYTHONPATH=src python3 scripts/build_index.py --sample --no-sentence-transformers
PYTHONPATH=src python3 app.py --server local --port 7860
```

## Configuration

Copy `.env.example` only if you need custom paths or provider settings. Do not commit a populated `.env`.

Common settings:

- `CLOUDMENTOR_MODEL_PROVIDER=mock`
- `CLOUDMENTOR_MODEL_PROVIDER=local`
- `CLOUDMENTOR_MODEL_PROVIDER=ollama`
- `CLOUDMENTOR_MODEL_PROVIDER=llama_cpp`
- `CLOUDMENTOR_MODEL_PROVIDER=huggingface`
- `CLOUDMENTOR_MODEL_PROVIDER=openai`
- `CLOUDMENTOR_MODEL_PROVIDER=gemini`
- `CLOUDMENTOR_MODEL_PROVIDER=xai`
- `CLOUDMENTOR_ANSWER_MODE=rag_extractive`
- `CLOUDMENTOR_ANSWER_MODE=rag`
- `CLOUDMENTOR_ANSWER_MODE=llm_fallback`
- `CLOUDMENTOR_ANSWER_MODE=llm_only`
- `CLOUDMENTOR_MODEL_NAME=qwen3:4b`
- `CLOUDMENTOR_PROVIDER_URL=http://localhost:11434`
- `CLOUDMENTOR_PROVIDER_API_KEY=""`
- `CLOUDMENTOR_OPENAI_API_KEY=""`
- `CLOUDMENTOR_GEMINI_API_KEY=""`
- `CLOUDMENTOR_XAI_API_KEY=""`
- `HF_TOKEN=""`
- `CLOUDMENTOR_LLM_MAX_TOKENS=500`
- `CLOUDMENTOR_LLM_TEMPERATURE=0.2`
- `CLOUDMENTOR_RETRIEVAL_TOP_K=4`
- `CLOUDMENTOR_RELEVANCE_THRESHOLD=0.12`

Compatibility aliases are also supported: `LLM_PROVIDER`, `LLM_MODEL`, `LLM_MAX_TOKENS`, and `LLM_TEMPERATURE`. `CLOUDMENTOR_MODEL_PROVIDER=local`, `local_llm`, or `local-llm` maps to local Ollama. `llamacpp`, `llama.cpp`, and `llama-cpp` map to `llama_cpp`. For Hugging Face, `HF_TOKEN` is the recommended token variable.

Answer modes:

- `rag_extractive`: default and recommended for exam prep. Retrieve local evidence and assemble the answer directly from the best passages, with a clickable recommended learning link in the chat answer. This mode does not require a running LLM.
- `rag`: retrieve local evidence, then ask the configured model provider to generate the final cited answer.
- `llm_fallback`: use local retrieved evidence first, then ask the configured LLM when retrieval has no hits.
- `llm_only`: bypass local retrieval and ask the configured LLM directly. Answers will not have local source citations.

RAG note: CloudMentor retrieves from the local knowledge base first. `rag_extractive` is the most source-faithful mode because it does not rewrite facts through an LLM. External LLMs are not treated as source databases. In `llm_fallback` or `llm_only`, hosted LLM responses are useful for broader tutoring, but uncited answers should still be verified against AWS documentation for exam decisions.

## No-Token Local LLM Option

For the simplest local LLM setup, use Ollama. This does not require OpenAI, Hugging Face, Gemini, xAI, or AWS API tokens. It does require the Ollama app/service and a local model downloaded to your machine.

Install Ollama separately, then pull a model only after you approve the disk usage:

```bash
ollama pull qwen3:4b
CLOUDMENTOR_MODEL_PROVIDER=local CLOUDMENTOR_ANSWER_MODE=llm_fallback CLOUDMENTOR_MODEL_NAME=qwen3:4b PYTHONPATH=src python app.py --server gradio
```

CloudMentor AI never downloads multi-gigabyte models automatically.

To bypass retrieval entirely and ask the local LLM directly:

```bash
CLOUDMENTOR_MODEL_PROVIDER=local CLOUDMENTOR_ANSWER_MODE=llm_only CLOUDMENTOR_MODEL_NAME=qwen3:4b PYTHONPATH=src python app.py --server gradio
```

You can use any model name that your local Ollama installation exposes, for example a Llama-family model, if it is already installed locally:

```bash
CLOUDMENTOR_MODEL_PROVIDER=local CLOUDMENTOR_ANSWER_MODE=llm_only CLOUDMENTOR_MODEL_NAME=llama3.1:8b PYTHONPATH=src python app.py --server gradio
```

## llama.cpp Option

Start a local llama.cpp compatible server with an approved local model file, then run:

```bash
CLOUDMENTOR_MODEL_PROVIDER=llama_cpp CLOUDMENTOR_ANSWER_MODE=llm_fallback CLOUDMENTOR_PROVIDER_URL=http://localhost:8080 PYTHONPATH=src python app.py --server gradio
```

## Hosted LLM API Options

Hugging Face, OpenAI, Google Gemini, and xAI Grok are optional hosted providers. They require a provider account and API key. Do not commit keys to `.env` or source control.

Hugging Face Inference Providers:

```bash
LLM_PROVIDER=huggingface LLM_MODEL=Qwen/Qwen3-4B-Instruct-2507 HF_TOKEN=<hf-token> CLOUDMENTOR_ANSWER_MODE=llm_fallback PYTHONPATH=src python app.py --server gradio
```

OpenAI Responses API:

```bash
CLOUDMENTOR_MODEL_PROVIDER=openai CLOUDMENTOR_ANSWER_MODE=llm_fallback CLOUDMENTOR_PROVIDER_API_KEY=<provider-key> PYTHONPATH=src python app.py --server gradio
```

Gemini Interactions API:

```bash
CLOUDMENTOR_MODEL_PROVIDER=gemini CLOUDMENTOR_ANSWER_MODE=llm_fallback CLOUDMENTOR_PROVIDER_API_KEY=<provider-key> PYTHONPATH=src python app.py --server gradio
```

xAI Responses API:

```bash
CLOUDMENTOR_MODEL_PROVIDER=xai CLOUDMENTOR_ANSWER_MODE=llm_fallback CLOUDMENTOR_PROVIDER_API_KEY=<provider-key> PYTHONPATH=src python app.py --server gradio
```

Provider-specific defaults are `Qwen/Qwen3-4B-Instruct-2507` for Hugging Face, `gpt-5.6` for OpenAI, `gemini-3.6-flash` for Gemini, and `grok-4.5` for xAI. Override with `CLOUDMENTOR_MODEL_NAME` or `LLM_MODEL` if your provider account exposes a different model.

## Sample-Data Mode

The bundled records in `data/sample/` summarize official AWS public materials including the CLF-C02 exam guide, Shared Responsibility Model, AWS Overview, Well-Architected Framework, Billing and Cost Management, AWS Support, AWS Glossary, IAM, Amazon EC2, a service catalog for the official CLF-C02 in-scope services, and current AWS AI/ML and generative-AI context.

As of the last bundled review date, Amazon Q and Amazon SageMaker AI are listed under the official CLF-C02 Machine Learning services. Amazon Bedrock and RAG are included as broader AWS generative-AI learning context because they are important current AWS services and architecture concepts, but the official CLF-C02 in-scope services page remains the source of truth for exam scope.

Seed and build:

```bash
PYTHONPATH=src python scripts/seed_sample_data.py
PYTHONPATH=src python scripts/build_index.py --sample --no-sentence-transformers
```

## Knowledge Ingestion

Approved sources must include:

- `doc_id`
- `title`
- `content`
- `source_url`
- `domain`
- `topic`
- `document_type`
- `last_reviewed`

Knowledge-base JSON files may also use common aliases: `id` for `doc_id`, `text` for `content`, and `url` for `source_url`.

Use public official AWS documentation where possible. Do not use leaked, copied, or reconstructed exam dumps.

Build from raw files:

```bash
PYTHONPATH=src python scripts/build_index.py --source data/raw
```

Build from the single consolidated knowledge base:

```bash
PYTHONPATH=src python scripts/build_index.py --source data/raw/aws_knowledge.json --no-sentence-transformers
```

## Application Startup

Gradio when installed:

```bash
PYTHONPATH=src python app.py --server gradio --port 7860
```

Stdlib local UI fallback:

```bash
PYTHONPATH=src python app.py --server local --port 7860
```

Open `http://127.0.0.1:7860`.

## Test Execution

```bash
PYTHONPATH=src python -m pytest
PYTHONPATH=src python -m ruff check .
PYTHONPATH=src python scripts/evaluate.py --sample --mock
PYTHONPATH=src python scripts/verify_project.py
```

If `pytest` or `ruff` are not installed, install the development dependencies or run the stdlib smoke checks noted in `docs/TEST_PLAN.md`.

## Troubleshooting

- Missing Gradio: run `python app.py --server local` or install `gradio`.
- Missing FAISS or Sentence Transformers: run `scripts/build_index.py --sample --no-sentence-transformers` for deterministic local fallback.
- Ollama unavailable: use `CLOUDMENTOR_MODEL_PROVIDER=mock` or start `ollama serve`.
- llama.cpp unavailable: use mock mode or verify the configured `CLOUDMENTOR_PROVIDER_URL`.
- Hosted LLM unavailable: verify the matching API key, provider URL, model name, account access, quota, and network connectivity.
- Insufficient evidence: add approved source records and rebuild the index, or use `CLOUDMENTOR_ANSWER_MODE=llm_fallback` with a local LLM for uncited fallback tutoring.
- Python 3.14 dependency issues: use Python 3.11 for the full dependency stack.

## Limitations

- The bundled knowledge base has summary-level service coverage, not complete AWS documentation coverage.
- Mock mode is deterministic and useful for demonstrations, but it is not a substitute for a local LLM.
- Hosted LLM fallback can improve coverage but does not provide local RAG citations unless local evidence was retrieved.
- Hosted model availability varies by account, provider, region, model, quota, and current provider support.
- Retrieval scores are similarity signals, not calibrated probabilities.
- The evaluation harness is transparent and local; groundedness still requires human review.
- No external deployment is included.

## Attribution

Source summaries are based on official public AWS documentation:

- AWS Certified Cloud Practitioner CLF-C02 Exam Guide: https://docs.aws.amazon.com/aws-certification/latest/cloud-practitioner-02/cloud-practitioner-02.html
- AWS Certification Benefits: https://aws.amazon.com/certification/benefits/
- In-Scope AWS Services: https://docs.aws.amazon.com/aws-certification/latest/cloud-practitioner-02/clf-02-in-scope-services.html
- Amazon Bedrock: https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html
- Amazon Bedrock Knowledge Bases and RAG: https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html
- Amazon Bedrock Agents: https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html
- Amazon Bedrock Guardrails: https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html
- Amazon Q Developer: https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/what-is.html
- Amazon SageMaker AI: https://docs.aws.amazon.com/sagemaker/latest/dg/whatis.html
- Amazon Kendra: https://docs.aws.amazon.com/kendra/latest/dg/how-it-works.html
- Hugging Face Hub environment variables and HF_TOKEN: https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables
- Hugging Face InferenceClient and chat completion: https://huggingface.co/docs/huggingface_hub/en/guides/inference
- OpenAI text generation and Responses API: https://platform.openai.com/docs/guides/text-generation
- Google Gemini text generation and Interactions API: https://ai.google.dev/gemini-api/docs/text-generation
- xAI Inference API: https://docs.x.ai/developers/rest-api-reference/inference/chat
- Overview of Amazon Web Services: https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html
- AWS Shared Responsibility Model: https://aws.amazon.com/compliance/shared-responsibility-model/
- AWS Well-Architected Framework: https://docs.aws.amazon.com/wellarchitected/2025-02-25/framework/welcome.html
- AWS Billing and Cost Management: https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/billing-what-is.html
- AWS Support Plans: https://docs.aws.amazon.com/awssupport/latest/user/aws-support-plans.html
- AWS Glossary: https://docs.aws.amazon.com/glossary/latest/reference/glos-chap.html

Third-party libraries are attributed in `docs/AI_USAGE_STATEMENT.md`.
