# CloudMentor AI Results Report

## Implementation Experience

CloudMentor AI was implemented as a modular local Python application with retrieval, generation, quiz, progress, security, evaluation, and UI components. The available local environment did not include Gradio, Sentence Transformers, FAISS, Pytest, or Ruff, so the implementation includes deterministic mock and fallback paths that can run without external downloads.

## Technologies

- Python standard library for the fallback server, SQLite, tests, HTTP clients, and JSON persistence.
- Optional Gradio Blocks browser interface.
- Optional Sentence Transformers and FAISS retrieval stack.
- Optional PyMuPDF and Beautiful Soup ingestion support.
- Optional Ollama or llama.cpp local model providers.

## Challenges

- Heavy machine-learning dependencies were not installed locally.
- Python 3.14 may not be supported by every package in the intended stack.
- Network and model downloads should not occur without user approval.

## Mitigation Strategies

- Added deterministic hash embeddings and JSON vector persistence for sample-mode operation.
- Added deterministic mock generation for tests and demonstrations.
- Added a standard-library browser UI fallback.
- Documented Python 3.11 as the recommended full-stack runtime.

## Testing

The project includes tests for configuration, answer modes, ingestion, metadata preservation, retrieval, domain filtering, service-catalog coverage, insufficient evidence, prompt-injection handling, quiz scoring, SQLite persistence, mock model behavior, UI creation, and end-to-end mock flow.

## Evaluation

The local evaluation script reports top-k retrieval success, unsupported-question handling, and retrieval latency. Human groundedness review should verify that RAG answers cite retrieved AWS evidence, `rag` mode declines unsupported questions, and LLM fallback answers are clearly labeled as uncited.

## Group Experience

Group member names and individual contribution details were not provided. Add verified member experience notes here before submission if required by the course.

## Lessons Learned

Local-first RAG projects should include deterministic mock paths so the interface, tests, and persistence can be verified before large model setup. Source attribution and insufficient-evidence behavior are essential for a learning assistant.

## Limitations

The bundled sample data covers the official in-scope service names at a summary level, but it is not complete AWS documentation. Results from the current environment should not be represented as full model or FAISS performance unless those dependencies are installed and tested.

## Future Improvements

- Expand the AWS source registry with more official public documents.
- Add richer service-comparison templates.
- Add exportable progress reports.
- Add more evaluation cases and usability tasks.
- Add optional streaming responses from local model providers.

## References

Amazon Web Services. (n.d.). *AWS Certified Cloud Practitioner (CLF-C02)*. AWS Documentation. https://docs.aws.amazon.com/aws-certification/latest/cloud-practitioner-02/cloud-practitioner-02.html

Amazon Web Services. (n.d.). *What is AWS Billing and Cost Management?* AWS Documentation. https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/billing-what-is.html
