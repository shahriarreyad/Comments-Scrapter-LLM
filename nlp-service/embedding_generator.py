import hashlib
import math
import numpy as np


def generate_embedding(text: str, dim: int = 32) -> dict:
    tokens = text.lower().replace('\n', ' ').split()
    vector = np.zeros(dim, dtype=float)

    for idx, token in enumerate(tokens):
        digest = hashlib.sha256(token.encode('utf-8')).digest()
        value = int.from_bytes(digest[:4], 'big') / 2**32
        vector[idx % dim] += value
        vector[(idx * 3) % dim] -= value * 0.2

    # Normalize to unit length for a stable embedding-like vector.
    norm = np.linalg.norm(vector)
    if norm:
        vector = vector / norm

    return {'embedding': vector.tolist()}
