"""Pinned CPU inference following the E5 model card's retrieval recipe."""

from __future__ import annotations

import hashlib
import os
import shutil
import urllib.error
import urllib.request
from functools import cached_property
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import onnxruntime as ort
from filelock import FileLock
from langchain_core.embeddings import Embeddings
from tokenizers import Tokenizer

REPOSITORY = "Xenova/multilingual-e5-small"
REVISION = "761b726dd34fb83930e26aab4e9ac3899aa1fa78"
FILES = {
    "onnx/model_quantized.onnx": "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193",
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
}
EMBEDDING_ID = f"e5-small-q8-{REVISION[:12]}-mean-v1"


class ModelUnavailable(RuntimeError):
    pass


def model_file(directory: Path, remote: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / Path(remote).name
    with FileLock(str(target) + ".lock", timeout=240):
        if target.exists():
            with target.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() == FILES[remote]:
                    return target
        url = f"https://huggingface.co/{REPOSITORY}/resolve/{REVISION}/{remote}"
        with NamedTemporaryFile(dir=directory, delete=False) as temp:
            pending = Path(temp.name)
        try:
            with urllib.request.urlopen(url, timeout=60) as source, pending.open("wb") as out:
                shutil.copyfileobj(source, out)
            with pending.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != FILES[remote]:
                    raise ModelUnavailable("Downloaded model file failed its integrity check.")
            os.replace(pending, target)
        except (OSError, urllib.error.URLError) as exc:
            raise ModelUnavailable("The embedding model could not be downloaded.") from exc
        finally:
            pending.unlink(missing_ok=True)
    return target


class E5Embeddings(Embeddings):
    def __init__(self, home: Path):
        self.directory = home / "models" / REVISION

    @cached_property
    def tokenizer(self):
        tokenizer = Tokenizer.from_file(str(model_file(self.directory, "tokenizer.json")))
        tokenizer.enable_truncation(max_length=512)
        tokenizer.enable_padding(pad_id=1, pad_token="<pad>")
        return tokenizer

    @cached_property
    def session(self):
        ort.disable_telemetry_events()
        options = ort.SessionOptions()
        options.intra_op_num_threads = min(os.cpu_count() or 1, 4)
        return ort.InferenceSession(
            str(model_file(self.directory, "onnx/model_quantized.onnx")),
            sess_options=options,
            providers=["CPUExecutionProvider"],
        )

    def _encode(self, texts: list[str], prefix: str) -> list[list[float]]:
        vectors = []
        for start in range(0, len(texts), 16):
            batch = self.tokenizer.encode_batch([prefix + t for t in texts[start : start + 16]])
            inputs = {
                "input_ids": np.asarray([t.ids for t in batch], dtype=np.int64),
                "attention_mask": np.asarray([t.attention_mask for t in batch], dtype=np.int64),
                "token_type_ids": np.asarray([t.type_ids for t in batch], dtype=np.int64),
            }
            states = self.session.run(
                None, {i.name: inputs[i.name] for i in self.session.get_inputs()}
            )[0]
            mask = inputs["attention_mask"][:, :, None]
            pooled = (states * mask).sum(axis=1) / mask.sum(axis=1)
            pooled /= np.linalg.norm(pooled, axis=1, keepdims=True).clip(min=1e-12)
            vectors.extend(pooled.astype(np.float32).tolist())
        return vectors

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._encode(texts, "passage: ")

    def embed_query(self, text: str) -> list[float]:
        return self._encode([text], "query: ")[0]
