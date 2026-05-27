from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """ 
    Centralized application settings

    Best Practice:
    - Do not hardcode secret in code
    - Load configuration from environment variables
    - Use separate values for local, staging and production 
    """

    database_url: str
    opensearch_url: str 
    qdrant_url: str 

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"

    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    reranker_model_name: str = "cross-encoder/ms-marco-miniLM-L-6-v2"

    opensearch_index_name: str = "rag_chunk"
    qdrant_collection_name: str = "rag_vectors"

    default_top_k: int = 5
    candidate_pool_size: int = 40
    rrf_k: int = 60

    class Config:
        env_file = ".env"

settings = Settings()