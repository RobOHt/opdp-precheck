"""Optional dense embeddings for hybrid retrieval (off by default; BM25 alone is the baseline).

Enable with `PRECHECK_EMBEDDINGS=1` or by passing an `Embedder` to `LabelIndex`. The bundled adapter
runs a small local model through `fastembed` (ONNX, CPU), installed with the `embed` extra; vectors for a
label are cached under `data/raw/embeddings/` so each label is embedded once.
"""
from __future__ import annotations

import hashlib
import os
from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

import numpy as np

DEFAULT_EMBED_MODEL = "BAAI/bge-small-en-v1.5"


class EmbeddingsUnavailable(RuntimeError):
    """The embedding backend is not installed or failed to load."""


class Embedder(Protocol):
    name: str

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        """L2 normalized vectors, one row per text."""
        ...


def embeddings_enabled() -> bool:
    return os.environ.get("PRECHECK_EMBEDDINGS", "").strip().lower() in ("1", "true", "yes")


def _normalize(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.where(norms == 0, 1.0, norms)


class FastEmbedEmbedder:
    """Local sentence embeddings via fastembed, with an on-disk cache keyed by the exact texts."""

    def __init__(self, model: str = DEFAULT_EMBED_MODEL, cache_dir: Path | None = None) -> None:
        try:
            from fastembed import TextEmbedding
        except ImportError as exc:
            raise EmbeddingsUnavailable("fastembed is not installed: pip install 'opdp-precheck[embed]'") from exc
        try:
            self._model = TextEmbedding(model_name=model)
        except Exception as exc:  # the model download or ONNX load failed; report it as unavailable
            raise EmbeddingsUnavailable(f"could not load embedding model {model}: {exc}") from exc
        self.name = model
        self.cache_dir = cache_dir

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        cache_path = None
        if self.cache_dir is not None:
            digest = hashlib.sha256("\x1f".join([self.name, *texts]).encode("utf-8")).hexdigest()[:24]
            cache_path = self.cache_dir / f"{digest}.npy"
            if cache_path.exists():
                return np.load(cache_path)
        vectors = _normalize(np.asarray(list(self._model.embed(list(texts))), dtype=np.float32))
        if cache_path is not None:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            np.save(cache_path, vectors)
        return vectors
