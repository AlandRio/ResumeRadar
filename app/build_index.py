from app.core.config import settings
from app.services.parser import PDFParser
from app.services.chunker import ChunkingService
from app.services.embedder import EmbedderFactory
from app.services.vector_store import VectorStore


def main():
    embedder = EmbedderFactory.create(settings.EMBEDDING_PROVIDER)
    store = VectorStore(embedder=embedder)
    store.clear()
    docs = PDFParser().parse_directory(settings.RAW_DATA_DIR)
    chunks = ChunkingService().chunk_documents(docs)
    stored = store.add_chunks(chunks)
    print(f"[build_index] {len(docs)} resumes indexed into {stored} chunks")
    if stored == 0:
        raise SystemExit("No chunks were indexed")


if __name__ == "__main__":
    main()
