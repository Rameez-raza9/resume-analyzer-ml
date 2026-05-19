"""
app/ml/loader.py — Load ML model once at startup (singleton pattern).

Faster predictions: model stays in memory instead of reloading per request.
"""

import pickle
import threading
from pathlib import Path
from typing import Any, Optional, Tuple

from app.utils.logger import get_logger

logger = get_logger(__name__)


class ModelLoader:
    """
    Thread-safe singleton that holds model.pkl and vectorizer.pkl.

    Usage:
        loader = ModelLoader(model_path, vectorizer_path)
        loader.load()
        model, vectorizer = loader.get_models()
    """

    _lock = threading.Lock()

    def __init__(self, model_path: Path, vectorizer_path: Path) -> None:
        self.model_path = model_path
        self.vectorizer_path = vectorizer_path
        self._model: Optional[Any] = None
        self._vectorizer: Optional[Any] = None
        self._loaded = False

    def load(self) -> None:
        """Load pickle files from disk (safe to call multiple times)."""
        with self._lock:
            if self._loaded:
                return

            if not self.model_path.exists() or not self.vectorizer_path.exists():
                raise FileNotFoundError(
                    f"ML files missing in {self.model_path.parent}. "
                    "Run: python train.py"
                )

            logger.info("Loading ML model from %s", self.model_path)
            with open(self.model_path, "rb") as f:
                self._model = pickle.load(f)
            with open(self.vectorizer_path, "rb") as f:
                self._vectorizer = pickle.load(f)

            self._loaded = True
            logger.info("ML model loaded successfully.")

    def get_models(self) -> Tuple[Any, Any]:
        """Return (classifier, vectorizer). Loads first if needed."""
        if not self._loaded:
            self.load()
        if self._model is None or self._vectorizer is None:
            raise RuntimeError("ML model failed to load.")
        return self._model, self._vectorizer

    @property
    def is_ready(self) -> bool:
        return self._loaded and self._model is not None
