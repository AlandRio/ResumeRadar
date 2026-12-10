from app.core.config import settings
from app.services.embedder import BaseEmbedder


def create_vector_store(embedder: BaseEmbedder):
    if settings.VECTOR_STORE.lower() == "numpy":
        from app.services.numpy_store import NumpyVectorStore
        return NumpyVectorStore(embedder=embedder)
    from app.services.vector_store import VectorStore
    return VectorStore(embedder=embedder)
