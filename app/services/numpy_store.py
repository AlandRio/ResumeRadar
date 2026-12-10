"""
Vector Store — lightweight NumPy cosine index for memory-constrained demos.
Same interface as the ChromaDB VectorStore, persisted to a JSON file.
"""
import json
import os
from typing import List, Dict, Any
import numpy as np
from app.core.config import settings
from app.services.embedder import BaseEmbedder


class NumpyVectorStore:

    def __init__(self, embedder: BaseEmbedder, path: str = None):
        self.embedder = embedder
        self.path = path or settings.NUMPY_INDEX_PATH
        self._reset()
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            if data["ids"]:
                self._ids = data["ids"]
                self._docs = data["documents"]
                self._metas = data["metadatas"]
                self._vecs = np.asarray(data["embeddings"], dtype=np.float32)
        print(f"[NumpyVectorStore] ✅ {self.path} | {self.count()} chunks")

    def _reset(self):
        self._ids: List[str] = []
        self._docs: List[str] = []
        self._metas: List[Dict[str, Any]] = []
        self._vecs = np.zeros((0, settings.EMBEDDING_DIM), dtype=np.float32)

    @staticmethod
    def _normalize(m: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(m, axis=-1, keepdims=True)
        norms[norms == 0] = 1.0
        return m / norms

    def _save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({
                "ids": self._ids,
                "documents": self._docs,
                "metadatas": self._metas,
                "embeddings": self._vecs.round(6).tolist(),
            }, f, ensure_ascii=False)

    def add_chunks(self, chunks: List[Dict[str, Any]]) -> int:
        if not chunks:
            return 0
        vecs = self._normalize(np.asarray(self.embedder.embed_texts([c["text"] for c in chunks]), dtype=np.float32))
        position = {cid: i for i, cid in enumerate(self._ids)}
        rows = []
        for chunk, vec in zip(chunks, vecs):
            cid = chunk["chunk_id"]
            if cid in position:
                i = position[cid]
                self._docs[i] = chunk["text"]
                self._metas[i] = chunk["metadata"]
                self._vecs[i] = vec
            else:
                position[cid] = len(self._ids)
                self._ids.append(cid)
                self._docs.append(chunk["text"])
                self._metas.append(chunk["metadata"])
                rows.append(vec)
        if rows:
            self._vecs = np.vstack([self._vecs, np.stack(rows)])
        self._save()
        print(f"[NumpyVectorStore] 💾 Upserted {len(chunks)} chunks.")
        return len(chunks)

    def query(self, query: str, top_k: int = settings.TOP_K) -> List[Dict[str, Any]]:
        if self.count() == 0:
            return []
        q = self._normalize(np.asarray(self.embedder.embed_query(query), dtype=np.float32))
        sims = self._vecs @ q
        order = np.argsort(-sims)[: min(top_k, self.count())]
        return [{
            "content": self._docs[i],
            "source": self._metas[i].get("filename", "unknown"),
            "chunk_id": self._metas[i].get("chunk_id", self._ids[i]),
            "score": round(float(sims[i]), 4),
            "metadata": self._metas[i],
        } for i in order]

    def count(self) -> int:
        return len(self._ids)

    def clear(self):
        self._reset()
        self._save()
        print("[NumpyVectorStore] 🗑️  Index cleared.")

    def get_all_metadata(self) -> List[Dict[str, Any]]:
        return list(self._metas)
