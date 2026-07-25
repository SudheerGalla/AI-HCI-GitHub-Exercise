# Third-Party Code and Model Attribution

## Libraries

- Gradio: browser UI framework. Project URL: https://www.gradio.app/
- Sentence Transformers: text embedding framework. Project URL: https://www.sbert.net/
- FAISS: vector similarity search. Project URL: https://github.com/facebookresearch/faiss
- PyMuPDF: PDF text extraction. Project URL: https://pymupdf.readthedocs.io/
- Beautiful Soup: HTML parsing. Project URL: https://www.crummy.com/software/BeautifulSoup/
- Hugging Face Hub: optional hosted inference client. Project URL: https://huggingface.co/docs/huggingface_hub/
- python-dotenv: optional local environment loading. Project URL: https://github.com/theskumar/python-dotenv
- Pytest: test runner. Project URL: https://docs.pytest.org/
- Ruff: Python linting and formatting. Project URL: https://docs.astral.sh/ruff/

Review dependency licenses before redistributing a packaged submission.

## Optional Models

- Qwen3-4B is the preferred local open-weight model family for this prototype when available in an approved quantized format through Ollama or llama.cpp.
- Hosted model providers Hugging Face, OpenAI, Google Gemini, and xAI are optional API integrations. They require user-provided API keys and are not bundled with this repository.
- The deterministic mock provider is built into this project for tests and demonstrations and does not claim language-model quality.

No model weights are bundled with this repository, and no large model download is performed automatically.

## AWS Source Material

Knowledge records should be based on official public AWS materials and include URLs, document identifiers, topics, domains, document type, and last-reviewed dates. Do not use proprietary exam dumps.

Bundled source summaries include official AWS documentation for CLF-C02, AWS Certification benefits, the CLF-C02 in-scope services list, Amazon Bedrock, Amazon Bedrock Knowledge Bases and RAG, Amazon Bedrock Agents, Amazon Bedrock Guardrails, Amazon Q, Amazon SageMaker AI, and Amazon Kendra.
