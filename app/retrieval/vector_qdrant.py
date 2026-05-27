from typing import Dict, Any, List, Optional
from uuid import uuid4

from qdrant_client import QdrantClient 
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    MatchAny,
)

from sentence_transformers import SentanceTransformer

from app.config import settings
from app.models import MetadataFilter

class QdrantVectorRetriever:
    """
    Vector retriever backed by Qdrant

    Why Qdrant?
    - Production-grade vector database.
    - Support payload metadata filtering
    - Suitable for semantic retrieval and RAG workloads.
    """

    def __init__(self):
        self.client = QdrantClient(url=settings.qdrant_url)
        self.collection_name = settings.qdrant_collection_name

        # Load embedding model once at startup.
        self.embedding_model = SentanceTransformer(
            settings.embedding_model_name
        )

    def create_collection_if_not_exists(self)-> None:
        """
        Create Qdrant collectinif it does not already exist.

        Best practice:
        - Use cosine distance for normalized semantics embeddings.
        - Keep vector size aligned with the embedding model output dimension.
        """

        collections = self.client.get_collections().collections
        existing_names = [collection.name for collection in collections]

        if self.collection_name in existing_names:
            return 

        # Determine vector size dynamically from the embedding model.
        test_embedding = self.embedding_model.encode("dimension check")
        vector_size = len(test_embedding)

        self.client.create_collection(
            collection_name = self.collection_name,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )

    def index_chunk(self, chunk: Dict[str, Any]) -> None:
        """
        Index one chunk into Qdrant

        The text is embedded into a vector.
        Metadata is stored as payload for filtering and citation
        """

        embedding = self.embedding_model.encode(
            chunk["text"],
            normalize_embeddings=True,
        ).tolist()

        metadata = chunk.get("metadata", {})

        payload = {
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "source": chunk["source"],
            "department": metadata.get("department"),
            "document_type": metadata.get("document_type"),
            "access_level": metadata.get("access_level"),
            "metadata": metadata,
        }

        point = PointStruct(
            id=str(uuid4()),
            vector=embedding,
            payload=payload,
        )

        self.client.upsert(
            collection_name=self.collection_name,
            points=[point],
        )

    def _build_qdrant_filter(
        self,
        filters: Optional[MetadataFilter],
        access_filter: Dict[str, Any],
    ) -> Filter:
        """
        Build Qdrant payload filter from RBAC and user metadata filters.

        This prevents the vector retriever from returning authorized chunks.
        """

        conditions = [
            FieldCondition(
                key="access_level",
                match=MatchAny(any=access_filter["allowed_access_levels"])
            ),
            FieldCondition(
                key="department",
                match=MatchAny(any=access_filter["allowed_departments"]),
            )
        ]

        if filters:
            filter_dict = filters.model_dump(exlude_none=True)

            for key, value in filter_dict.items():
                conditions.append(
                    FieldCondition(
                        key=key,
                        match=MatchValue(value=value),
                    )
                )
        return Filter(must=conditions)

    def search(self,
            query: str,
            filters: Optional[MetadataFilter],
            access_filter: Dict[str, Any],
            top_k: int,
            ) -> List[Dict[str, Any]]:
        
        """
        Run semantic vector search with metadata and access-control filters.
        """

        query_embedding = self.embedding_model.encode(
            query,
            normalize_embeddings=True,
        ).tolist()

        qdrant_filter = self._build_qdrant_filter(
            filters=filters,
            access_filter=access_filter,
        )

        hits = self.client.search(
            collection_name = self.collection_name,
            query_vector = query_embedding,
            query_filter = qdrant_filter,
            limit=top_k,
            with_payload=True,
        )

        results = []

        for rank, hit in enumerate(hits, start=1):
            payload = hit.payload or {}

            results.append({
                "chunk_id": payload["chunk_id"],
                "text": payload["text"],
                "source": payload["source"],
                "metadata": payload.get("metadata", {}),
                "rank": rank,
                "score": float(hit.score),
                "retriever": "vector",
            })

        return results