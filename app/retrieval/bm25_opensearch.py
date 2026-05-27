from typing import Dict, Any, List, Optional

from opensearchpy import OpenSearch 

from app.config import settings
from app.config import MetadataFilter

class OpenSearchBM25Retriever:
    """
    BM25 retriever backed by OpenSearch.

    Why OpenSearch?
    - Production-grade keyword search.
    - BM25 scoring by default.
    - Supports filters, analyzers, highlighting, and scaling.
    """

    def __init__(self):
        self.client = OpenSearch(settings.opensearch_url)
        self.index_name = settings.opensearch_index_name

    
    def create_index_if_not_exists(self)->None:
        """
        Create the OpenSearch index for document chunks.

        Best Practice"
        - Define explicit mappings.
        - Keep searchable text separate from filterable metadata
        """

        if self.client.index.exists(index=self.index_name):
            return

        index_body = {
            "settings": {
                "index": {
                    "number_of_shards": 1,
                    "number_of_replicas": 0
                }
            }
        }

        self.client.indices.create(
            index=self.index_name,
            body=index_body
        )

    def index_chunk(self, chunk: Dict[str, Any]) -> None:
        """
        Index one chunk into OpenSearch

        Each chunk is indexed with both text and metadata
        """

        metadata = chunk.get("metadata", {})

        document = {
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "source": chunk["source"],
            "department": metadata.get("department"),
            "document_type": metadata.get("document_type"),
            "access_level": metadata.get("access_level"),
            "metadata": metadata
        }

        self.client.index(
            index =self.index_name,
            id = chunk["chunk_id"],
            body=document,
            refresh = True,
        )

    def _build_filter_clauses(
        self,
        filters: Optional[MetadataFilter],
        access_filter: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
    """
    Convert user filter and RBAC permission into OpenSearch filter clauses
    """

        clauses = []

        # Enforce RBAC department restrictions.
        clauses.append({
            "terms": {
                "department": access_filter["allowed_departments"]
            }
        })

        # Apply optional user-selected metadata filters.
        if filters:
            filter_dict = filters.model_dump(exlude_none=True)

            for key, value in filter_dict.items():
                clauses.append({
                    "term": {
                        key: value 
                    }
                })
        return  clauses

    def search(self, query: str, filters: Optional[MetadataFilter],
               access_filter: Dict[str, Any], top_k: int)-> List[Dict[str, Any]]:
        """
        Run BM25 search with metadata and RBAC filters.
        """

        filter_clauses = self._build_filter_clauses(
            filters=filters,
            access_filter=access_filter,
        )

        search_body = {
            "size": top_k,
            "query": {
                "bool": {
                    "must": {
                        "match": {
                            "text": query 
                        }
                    },
                    "filter": filter_clauses
                }
            }
        }

        response = self.client.search(
            index=self.index_name,
            body=search_body,
        )

        results = []

        for rank, hit in enumerate(response["hits"]["hits"], start=1):
            source = hit["_source"]

            results.append({
                "chunk_id": source["chunk_id"],
                "text": source["text"],
                "source": source["source"],
                "metadata": source.get("metadata", {}),
                "rank": rank,
                "score": float(hits["_score"]),
                "retriever": "bm25",
            })
        
        return results 
