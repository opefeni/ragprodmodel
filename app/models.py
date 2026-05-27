from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class MetadataFilter(BaseModel):
    """
    User-provided filters for narrowing retrieval.

    These filters should map to document metadata and access-control fields.
    """

    department: Optional[str]= None
    document_type: Optional[str] = None
    access_level: Optional[str] = None
    source: Optional[str] = None 


class AskRequest(BaseModel):
    """
    Request model for the /ask endpoint
    """
    question: str = Field(..., min_length=3)
    top_k: int = Field(default=8, ge=1, le=20)
    filters: Optional[MetadataFilter] = None 


class SourceChunk(BaseModel):
    """
    Source chunk returned to the user for transparency and citation
    """

    chunk_id: str 
    source: str 
    text: str 
    score: float
    metadata: Dict[str, Any]


class AskResponse(BaseModel):
    """
    API response for a RAG application
    """

    answer: str 
    sources: List[SourceChunk]


class UserContext(BaseModel):
    """
    Simplified authenticated user context

    In production, this should come from your identity provider
    """

    user_id: str
    roles: List[str]
    department: List[str]
    access_level: List[str]
    