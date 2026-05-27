from typing import List, Dict, Any

from app.config import settings
from app.models import MetadataFilter, UserContext
from app.auth import build_access_filter
from app.retrieval.bm25_opensearch import OpenSearchBM25Retriever
from app.retrieval.vector_qdrant import QdrantVectorRetriever
from app.retrieval.fusion import reciprocal_rank_fusion
from app.retrieval.reranker import CrossEncoderRanker

class RetrievalService:
    """
    Coordinates the full retrieval pipeline

    1. Apply RBAC and metadata filters.
    2. Run BM25 search
    3. Run vector search
    4. Fuse results using RRF
    5. Rerank final candidates.
    """

    