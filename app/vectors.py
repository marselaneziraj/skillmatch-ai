"""Run the Sentence Transformers MiniLM export locally, including masked pooling."""

import hashlib

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from .catalog import DATA, ROOT, load

MODEL = ROOT / "model"


def documents(roles):
    return [
        f"{r['title']}. {r['description'][:450]} Skills: "
        + ", ".join(r["essential"][:18])
        for r in roles
    ]


def signature(docs):
    return hashlib.sha256("\n".join(docs).encode()).hexdigest()


class Encoder:
    def __init__(self):
        self.tok = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
        self.tok.enable_padding()
        self.tok.enable_truncation(max_length=256)
        config = ort.SessionOptions()
        config.intra_op_num_threads = 4
        self.net = ort.InferenceSession(
            str(MODEL / "model_quint8_avx2.onnx"),
            config,
            providers=["CPUExecutionProvider"],
        )

    def encode(self, texts):
        tokens = self.tok.encode_batch(texts)
        inputs = {
            key: np.array([getattr(t, attr) for t in tokens], dtype=np.int64)
            for key, attr in [
                ("input_ids", "ids"),
                ("attention_mask", "attention_mask"),
                ("token_type_ids", "type_ids"),
            ]
        }
        hidden = self.net.run(None, inputs)[0]
        mask = inputs["attention_mask"][:, :, None].astype("float32")
        return unit((hidden * mask).sum(1) / mask.sum(1))

    def profile(self, text):
        words = text.split()
        chunks = [" ".join(words[i : i + 110]) for i in range(0, len(words), 110)]
        return unit(
            np.vstack(
                [self.encode(chunks[i : i + 8]) for i in range(0, len(chunks), 8)]
            ).mean(0, keepdims=True)
        )


def unit(x):
    return np.ascontiguousarray(
        x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-8), dtype="float32"
    )


if __name__ == "__main__":
    docs = documents(load()["roles"])
    encoder = Encoder()
    matrix = np.vstack(
        [encoder.encode(docs[i : i + 16]) for i in range(0, len(docs), 16)]
    )
    np.savez(DATA / "vectors.npz", vectors=matrix, signature=signature(docs))
    print(matrix.shape)
