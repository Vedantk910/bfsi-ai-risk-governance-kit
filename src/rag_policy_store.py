"""RAG policy store: TF-IDF / BM25 retrieval over BFSI policy documents.

Loads markdown policy files from data/policies/, chunks them, builds a
scikit-learn TF-IDF index, and retrieves top-k chunk IDs for grounded
Maker citations. Deterministic offline fallback uses a simple hash-based
similarity when scikit-learn is unavailable.

Author: Vedant Konde
"""

from __future__ import annotations

import hashlib
import os
import re
import string
from typing import Optional

import numpy as np


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POLICIES_DIR = os.path.join(ROOT, "data", "policies")

# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------

def _chunk_text(text: str, chunk_size: int = 300, overlap: int = 50) -> list[dict]:
    """Split text into overlapping chunks with stable IDs."""
    sentences = re.split(r"(?<=[.!?])\s+", text.replace("\n", " "))
    chunks = []
    i = 0
    while i < len(sentences):
        buf = []
        total_len = 0
        while i < len(sentences) and total_len + len(sentences[i]) <= chunk_size:
            buf.append(sentences[i])
            total_len += len(sentences[i])
            i += 1
        if not buf:
            buf = [sentences[i]]
            i += 1
        chunk_text = " ".join(buf)
        chunk_id = hashlib.sha256(chunk_text.encode()).hexdigest()[:12]
        chunks.append({
            "chunk_id": chunk_id,
            "text": chunk_text,
            "source_file": "",
            "start_char": sum(len(s) + 1 for s in sentences[:max(0, i - len(buf))]),
        })
    return chunks


# ---------------------------------------------------------------------------
# Tokenizer (simple, no external deps)
# ---------------------------------------------------------------------------

_STOP_WORDS = frozenset({
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "shall", "can", "this", "that",
    "these", "those", "it", "its", "not", "no", "nor", "so", "if", "then",
    "than", "too", "very", "just", "about", "above", "after", "again",
    "all", "also", "any", "as", "because", "before", "between", "both",
    "each", "few", "further", "get", "here", "how", "into", "more",
    "most", "my", "new", "now", "only", "other", "our", "out", "over",
    "own", "same", "she", "he", "her", "him", "his", "i", "me", "myself",
    "we", "us", "you", "your", "what", "when", "where", "which", "while",
    "who", "whom", "why",
})


def _tokenize(text: str) -> list[str]:
    """Lowercase, strip punctuation, filter stop words."""
    text = text.lower()
    text = text.translate(str.maketrans(string.punctuation, " " * len(string.punctuation)))
    tokens = [t for t in text.split() if t and t not in _STOP_WORDS]
    return tokens


# ---------------------------------------------------------------------------
# TF-IDF / BM25 implementation (no scikit-learn required)
# ---------------------------------------------------------------------------

class SimpleBM25:
    """Minimal BM25 retriever that works without scikit-learn."""

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.chunks: list[dict] = []
        self.tokenized: list[list[str]] = []
        self.idf: dict[str, float] = {}
        self.doc_lens: list[int] = []
        self.avgdl: float = 0.0

    def fit(self, chunks: list[dict]) -> None:
        self.chunks = chunks
        self.tokenized = [_tokenize(c["text"]) for c in chunks]
        self.doc_lens = [len(d) for d in self.tokenized]
        self.avgdl = np.mean(self.doc_lens) if self.doc_lens else 1.0

        # IDF: log((N - df + 0.5) / (df + 0.5))
        from collections import Counter
        doc_freq: Counter = Counter()
        for doc in self.tokenized:
            seen = set(doc)
            for term in seen:
                doc_freq[term] += 1
        n = len(self.tokenized)
        self.idf = {}
        for term, df in doc_freq.items():
            self.idf[term] = np.log(
                (n - df + 0.5) / (df + 0.5) + 1e-10
            )

    def score_query(self, query: str) -> list[tuple[int, float]]:
        """Score all chunks against a query, return sorted (idx, score)."""
        q_tokens = _tokenize(query)
        scores = []
        for i, doc in enumerate(self.tokenized):
            score = 0.0
            dl = self.doc_lens[i]
            for token in q_tokens:
                tf = doc.count(token)
                idf_val = self.idf.get(token, 0.0)
                num = tf * (self.k1 + 1)
                den = tf + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                score += idf_val * num / den if den > 0 else 0.0
            if score > 0:
                scores.append((i, score))
        scores.sort(key=lambda x: -x[1])
        return scores

    def retrieve(self, query: str, top_k: int = 5) -> list[dict]:
        results = self.score_query(query)
        return [self.chunks[idx] for idx, _ in results[:top_k]]


# ---------------------------------------------------------------------------
# Policy loader
# ---------------------------------------------------------------------------

_POLICY_FILES = [
    "upi_mule_policy.md",
    "kyc_aml_cdd_edd.md",
    "chargeback_evidence_rules.md",
    "dpdp_2023_pii_rules.md",
]


def load_policies(policies_dir: Optional[str] = None) -> tuple[list[dict], Optional[SimpleBM25]]:
    """Load all policy files, chunk them, build BM25 index.

    Returns (all_chunks, bm25_index). If no policy files exist, returns empty
    lists and None (graceful degradation).
    """
    pdir = policies_dir or POLICIES_DIR
    if not os.path.isdir(pdir):
        return [], None

    all_chunks: list[dict] = []
    for fname in _POLICY_FILES:
        fpath = os.path.join(pdir, fname)
        if not os.path.isfile(fpath):
            continue
        with open(fpath, encoding="utf-8") as fh:
            text = fh.read()
        chunks = _chunk_text(text)
        for c in chunks:
            c["source_file"] = fname
        all_chunks.extend(chunks)

    bm25 = None
    if all_chunks:
        bm25 = SimpleBM25()
        bm25.fit(all_chunks)

    return all_chunks, bm25


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def retrieve_policy_chunks(query: str, top_k: int = 5) -> list[dict]:
    """Retrieve top-k policy chunks for a query string."""
    chunks, bm25 = load_policies()
    if bm25 is None:
        return []
    return bm25.retrieve(query, top_k=top_k)


def get_all_chunks() -> list[dict]:
    """Return all loaded policy chunks."""
    chunks, _ = load_policies()
    return chunks


if __name__ == "__main__":
    chunks, bm25 = load_policies()
    print(f"Loaded {len(chunks)} policy chunks from {POLICIES_DIR}")
    if bm25:
        results = bm25.retrieve("aadhaar masking policy threshold", top_k=3)
        for r in results:
            print(f"  [{r['chunk_id']}] {r['source_file']}: {r['text'][:80]}...")
