from __future__ import annotations

import argparse
from pathlib import Path

from cloudmentor.config import CloudMentorConfig
from cloudmentor.retrieval.indexer import build_index


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the CloudMentor AI retrieval index.")
    parser.add_argument("--sample", action="store_true", help="Use bundled sample AWS records.")
    parser.add_argument("--source", action="append", help="Source path to ingest. May be repeated.")
    parser.add_argument(
        "--no-sentence-transformers",
        action="store_true",
        help="Use deterministic hash embeddings instead of Sentence Transformers.",
    )
    args = parser.parse_args()

    config = CloudMentorConfig.from_env()
    if args.sample:
        paths = [config.sample_dir]
    elif args.source:
        paths = [Path(value) for value in args.source]
    else:
        paths = None
    summary = build_index(
        config,
        source_paths=paths,
        prefer_sentence_transformers=not args.no_sentence_transformers,
    )
    print("Index build summary:")
    for key, value in summary.items():
        print(f"- {key}: {value}")


if __name__ == "__main__":
    main()
