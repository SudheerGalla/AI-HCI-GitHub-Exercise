# AI Usage and Attribution Statement

## AI Assistance

AI assistance was used to generate and organize application code, tests, documentation templates, sample source summaries, and summary-level service catalog records. Human review remains responsible for verifying correctness, running tests, approving model downloads, adding deeper AWS source material, and validating academic submission requirements.

## Source Attribution

The bundled sample knowledge records summarize official public AWS materials:

- AWS Certified Cloud Practitioner CLF-C02 Exam Guide.
- AWS Certification Benefits.
- CLF-C02 In-Scope AWS Services.
- Amazon Bedrock, including foundation models, Knowledge Bases, Agents, Guardrails, and evaluations.
- Amazon Q Developer and Amazon Q Business.
- Amazon SageMaker AI.
- Amazon Kendra.
- Overview of Amazon Web Services.
- AWS Shared Responsibility Model.
- AWS Well-Architected Framework.
- AWS Billing and Cost Management.
- AWS Support Plans.
- AWS Glossary.

The sample records cover the official in-scope service names at a summary level, plus current AWS AI/ML and generative-AI context. Amazon Bedrock and RAG records are included as broader AWS generative-AI study context; the official CLF-C02 in-scope services page remains the source of truth for exam scope.

## Model Attribution

The default provider is a deterministic mock provider for local tests and demonstrations. Optional local open-weight inference may use Qwen3-4B through Ollama or llama.cpp if the user installs and approves the model separately. Optional hosted inference can use Hugging Face, OpenAI, Google Gemini, or xAI when the user provides a provider API key through environment variables such as `HF_TOKEN` or `CLOUDMENTOR_PROVIDER_API_KEY`. Hosted providers may have account, billing, quota, network, and data-handling requirements controlled by the provider. No multi-gigabyte model is downloaded automatically, and no hosted API key is bundled.

## Third-Party Code and Libraries

The project is designed to use:

- Gradio for the browser interface.
- Sentence Transformers for embeddings.
- FAISS for vector search.
- PyMuPDF for PDF extraction.
- Beautiful Soup for optional HTML extraction.
- Hugging Face Hub for optional hosted inference.
- python-dotenv for optional local `.env` loading.
- Pytest for automated tests.
- Ruff for lightweight quality checks.

See each dependency's own license before redistribution.

## Exam Content Statement

Generated practice questions are original study questions based on public AWS learning objectives and source summaries. They are not official AWS exam questions and must not be represented as leaked, copied, reconstructed, or guaranteed exam content.

## Limitations

AI-generated text may contain mistakes. Use cited AWS sources for final study decisions. Do not enter credentials, access keys, tokens, account numbers, or personal information into the app.
