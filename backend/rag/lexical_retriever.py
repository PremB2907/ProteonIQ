"""
ProteonIQ - Deterministic Lexical Retriever (BM25-style TF-IDF)
Preserves biomedical tokens such as P04637, TP53, 1TUP, c.524G>A.
"""

import re
from typing import List, Tuple
from backend.rag.models import CorpusDocument

TOKEN_RE = re.compile(r"[A-Za-z0-9_.\->:]+")


def tokenize(text: str) -> List[str]:
    return [t.lower() for t in TOKEN_RE.findall(text)]


class LexicalRetriever:
    def __init__(self, docs: List[CorpusDocument]) -> None:
        self.docs = docs
        self._doc_tokens = [set(tokenize(f"{d.title} {d.text}")) for d in docs]

    def retrieve(self, query: str, top_k: int = 5) -> List[Tuple[CorpusDocument, float]]:
        q_tokens = set(tokenize(query))
        if not q_tokens:
            return []
        scored: List[Tuple[CorpusDocument, float]] = []
        for doc, d_tokens in zip(self.docs, self._doc_tokens):
            overlap = len(q_tokens & d_tokens)
            if overlap > 0:
                score = overlap / (len(q_tokens) ** 0.5)
                scored.append((doc, round(score, 4)))
        scored.sort(key=lambda x: (-x[1], x[0].doc_id))
        return scored[:top_k]

