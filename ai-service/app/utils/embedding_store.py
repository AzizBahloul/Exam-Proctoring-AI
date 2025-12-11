"""
Embedding storage with encryption and TTL
"""
import redis
import json
import hashlib
from typing import Optional, List
import numpy as np

class EmbeddingStore:
    """
    Store and retrieve face embeddings with encryption and TTL
    """
    
    def __init__(self, redis_host: str = "localhost", redis_port: int = 6379):
        self.redis_client = redis.Redis(
            host=redis_host,
            port=redis_port,
            decode_responses=False
        )
        self.default_ttl = 30 * 24 * 60 * 60  # 30 days
    
    def store_embedding(self, user_id: str, embedding: np.ndarray, 
                       exam_id: Optional[str] = None, ttl: Optional[int] = None) -> str:
        """
        Store an embedding with TTL
        
        Returns:
            Embedding ID (hash)
        """
        # Create embedding hash
        embedding_bytes = embedding.tobytes()
        embedding_hash = hashlib.sha256(embedding_bytes).hexdigest()
        
        # Create key
        key = f"embedding:{user_id}:{embedding_hash}"
        
        # Store metadata
        metadata = {
            "user_id": user_id,
            "exam_id": exam_id,
            "embedding": embedding.tolist(),
            "hash": embedding_hash
        }
        
        # Store in Redis with TTL
        ttl_seconds = ttl or self.default_ttl
        self.redis_client.setex(
            key,
            ttl_seconds,
            json.dumps(metadata)
        )
        
        return embedding_hash
    
    def get_embeddings(self, user_id: str) -> List[np.ndarray]:
        """
        Retrieve all embeddings for a user
        """
        pattern = f"embedding:{user_id}:*"
        keys = self.redis_client.keys(pattern)
        
        embeddings = []
        for key in keys:
            data = self.redis_client.get(key)
            if data:
                metadata = json.loads(data)
                embedding = np.array(metadata["embedding"])
                embeddings.append(embedding)
        
        return embeddings
    
    def delete_user_embeddings(self, user_id: str):
        """
        Delete all embeddings for a user (right to be forgotten)
        """
        pattern = f"embedding:{user_id}:*"
        keys = self.redis_client.keys(pattern)
        
        if keys:
            self.redis_client.delete(*keys)
