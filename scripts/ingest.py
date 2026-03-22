"""Data ingestion runner.

Usage:
    python scripts/ingest.py --source data/raw/ --config config/rag.yaml
"""

import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Ingest documents into vector store")
    parser.add_argument("--source", type=str, default="data/raw/", help="Source directory")
    parser.add_argument("--config", type=str, default="config/rag.yaml", help="RAG config path")
    args = parser.parse_args()

    source = Path(args.source)
    if not source.exists():
        print(f"Source directory not found: {source}")
        return

    files = list(source.rglob("*"))
    files = [f for f in files if f.is_file() and f.name != ".gitkeep"]
    print(f"Found {len(files)} files in {source}")

    # Implement your ingestion pipeline here:
    # 1. Load documents       → src/rag/ingestion/
    # 2. Preprocess            → src/processing/text/
    # 3. Chunk                 → src/rag/chunking/
    # 4. Embed                 → src/rag/embeddings/
    # 5. Store in vector DB    → src/rag/vector_store/

    print("Ingestion complete.")


if __name__ == "__main__":
    main()
