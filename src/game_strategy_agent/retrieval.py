from __future__ import annotations

import math
import re
from collections import Counter

from .mock_data import GUIDE_DOCS, WIKI_PAGES
from .models import RetrievedDocument


def tokenize(text: str) -> list[str]:
    normalized = re.sub(r"[^\w\u4e00-\u9fff]+", " ", text.lower())
    tokens: list[str] = []
    for token in normalized.split():
        if not token:
            continue
        tokens.append(token)
        if re.fullmatch(r"[\u4e00-\u9fff]+", token):
            if len(token) <= 4:
                tokens.append(token)
            for size in (2, 3):
                for index in range(0, max(len(token) - size + 1, 0)):
                    tokens.append(token[index : index + size])
    return tokens


class SimpleRetriever:
    """A lightweight lexical retriever that mimics the retrieval stage."""

    def __init__(self, documents: list[RetrievedDocument]) -> None:
        self._documents = documents
        self._doc_terms = [Counter(tokenize(" ".join([doc.title, doc.content, " ".join(doc.tags)]))) for doc in documents]
        self._idf = self._build_idf()

    def _build_idf(self) -> dict[str, float]:
        doc_count = len(self._documents)
        term_document_frequency: Counter[str] = Counter()
        for term_map in self._doc_terms:
            for term in term_map:
                term_document_frequency[term] += 1

        return {
            term: math.log((1 + doc_count) / (1 + frequency)) + 1.0
            for term, frequency in term_document_frequency.items()
        }

    def search(self, query: str, top_k: int = 3) -> list[RetrievedDocument]:
        query_terms = Counter(tokenize(query))
        scored: list[RetrievedDocument] = []

        for document, term_map in zip(self._documents, self._doc_terms):
            score = 0.0
            for term, query_weight in query_terms.items():
                if term not in term_map:
                    continue
                score += query_weight * term_map[term] * self._idf.get(term, 1.0)

            if score <= 0:
                continue

            scored.append(
                RetrievedDocument(
                    source=document.source,
                    title=document.title,
                    content=document.content,
                    tags=document.tags,
                    score=round(score, 3),
                )
            )

        return sorted(scored, key=lambda doc: doc.score, reverse=True)[:top_k]


class KnowledgeHub:
    def __init__(self) -> None:
        self.wiki_retriever = SimpleRetriever(WIKI_PAGES)
        self.guide_retriever = SimpleRetriever(GUIDE_DOCS)

    def search_wiki(self, query: str, top_k: int = 3) -> list[RetrievedDocument]:
        return self.wiki_retriever.search(query, top_k=top_k)

    def search_guides(self, query: str, top_k: int = 3) -> list[RetrievedDocument]:
        return self.guide_retriever.search(query, top_k=top_k)
