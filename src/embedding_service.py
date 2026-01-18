"""
Embedding Service - Task 9.4
Generates vector embeddings for semantic search (optional)
"""
from typing import Optional, List
from src.logger import StructuredLogger


class EmbeddingService:
    """Generates vector embeddings using OpenAI API"""
    
    def __init__(self, api_key: Optional[str], logger: StructuredLogger):
        """Initialize embedding service
        
        Args:
            api_key: OpenAI API key (None to disable embeddings)
            logger: Structured logger instance
        """
        self.api_key = api_key
        self.logger = logger
        self.client = None
        self._cache = {}
        
        if self.is_enabled():
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=api_key)
                self.logger.info("embedding", "OpenAI embedding service enabled")
            except ImportError:
                self.logger.warning("embedding", "OpenAI library not installed, embeddings disabled")
                self.client = None
        else:
            self.logger.info("embedding", "Embedding service disabled (no API key)")
    
    def is_enabled(self) -> bool:
        """Check if embedding service is enabled"""
        return self.api_key is not None and self.api_key.strip() != ""
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text
        
        Args:
            text: Text to embed
            
        Returns:
            List of 1536 floats, or None if service disabled or error
        """
        if not self.is_enabled() or not self.client:
            return None
        
        if not text or not text.strip():
            return None
        
        # Check cache
        if text in self._cache:
            return self._cache[text]
        
        try:
            response = self.client.embeddings.create(
                model="text-embedding-3-small",
                input=text[:8000]  # Limit to 8000 chars to avoid token limits
            )
            embedding = response.data[0].embedding
            
            # Cache result
            self._cache[text] = embedding
            
            return embedding
            
        except Exception as e:
            self.logger.error("embedding", f"Failed to generate embedding: {str(e)}")
            return None
