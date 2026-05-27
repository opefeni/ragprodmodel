from typing import List, Dict, Any 
from sentence_transformers import CrossEncoder
from app.config import settings 


class CrossEncoderRanker:
    """
    Rerank fused retrieval results using cross-encoder model.

    Why reranking?
    - BM25 and vector search are recall-oriented.
    - Reranking improves final precision.
    - The reranker directly evalusates query + chunk relevance
    """

    def __init__(self):
        self.model = CrossEncoder(settings.reranker_model_name)

    def rerank(
        self,
        query: str,
        candidates: List[Dict[str, Any]],
        top_k: int,
    ) -> List[Dict[str, Any]]:
        """
        Rerank candidate chunks and return the best top_k chunks.
        """
        if not candidates:
            return []

        pairs = [
            [query, candidate["text"]]
            for candidate in candidates
        ]

        reranked = []

        for candidate, score in zip(candidates, scores):
            reranked.append(
                {
                    **candidate,
                    "rerank_score": float(score),
                }
            )

        reranked.sort(
            key=lambda item: item["rerank_score"],
            reverse=True
        )

        return reranked[:top_k]


