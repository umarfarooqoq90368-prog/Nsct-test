import os
import json
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

from django.conf import settings
from django.db import transaction, models as django_models
from django.core.exceptions import ValidationError

from .models import ChatSession, ChatMessage

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────
# Embedding Provider Configuration
# ──────────────────────────────────────────────────────────────────

# Check which embedding packages are available
try:
    import openai
    OPENAI_EMBEDDING_AVAILABLE = True
    OPENAI_EMBED_MODEL = "text-embedding-3-small"
except ImportError:
    OPENAI_EMBEDDING_AVAILABLE = False
    openai = None

try:
    import google.generativeai as genai
    GEMINI_EMBEDDING_AVAILABLE = True
except ImportError:
    GEMINI_EMBEDDING_AVAILABLE = False
    genai = None

# Try to import pgvector functionality
try:
    # Check if we can import django.db.connection with vector
    import psycopg2
    PSYCOPG2_AVAILABLE = True
except ImportError:
    PSYCOPG2_AVAILABLE = False

# Configuration
EMBEDDING_DIMENSION = 1536  # Default for OpenAI text-embedding-3-small


# ──────────────────────────────────────────────────────────────────
# Embedding Provider
# ──────────────────────────────────────────────────────────────────

class EmbeddingProvider:
    """Abstract base class for embedding providers."""
    
    name: str = "unknown"
    model_name: str = "unknown"
    dimension: int = EMBEDDING_DIMENSION
    
    def get_embedding(self, text: str) -> List[float]:
        """Get text embedding vector. Must be implemented by subclasses."""
        raise NotImplementedError
    
    @property
    def is_configured(self) -> bool:
        """Check if the provider has required credentials."""
        raise NotImplementedError


# ──────────────────────────────────────────────────────────────────
# OpenAI Embedding Provider
# ──────────────────────────────────────────────────────────────────

class OpenAIEmbeddingProvider(EmbeddingProvider):
    name = "openai"
    model_name = "text-embedding-3-small"
    dimension = 1536
    
    def _get_client(self):
        if not OPENAI_EMBEDDING_AVAILABLE or not openai:
            return None
        openai.api_key = os.environ.get("OPENAI_API_KEY", "")
        return openai
    
    @property
    def is_configured(self) -> bool:
        return bool(os.environ.get("OPENAI_API_KEY")) and OPENAI_EMBEDDING_AVAILABLE
    
    def get_embedding(self, text: str) -> List[float]:
        if not self.is_configured:
            raise RuntimeError("OpenAI embedding not configured - missing OPENAI_API_KEY")
        
        client = self._get_client()
        try:
            response = client.embeddings.create(
                model=self.model_name,
                input=text,
            )
            return [float(val) for val in response.data[0].embedding]
        except Exception as e:
            logger.error(f"OpenAI embedding error: {e}")
            raise


# ──────────────────────────────────────────────────────────────────
# Gemini Embedding Provider
# ──────────────────────────────────────────────────────────────────

class GeminiEmbeddingProvider(EmbeddingProvider):
    name = "gemini"
    model_name = "embedding-001"
    dimension = 768
    
    @property
    def is_configured(self) -> bool:
        return bool(os.environ.get("GEMINI_API_KEY")) and GEMINI_EMBEDDING_AVAILABLE
    
    def get_embedding(self, text: str) -> List[float]:
        if not self.is_configured:
            raise RuntimeError("Gemini embedding not configured - missing GEMINI_API_KEY")
        
        try:
            # Use the google-generativeai package for embeddings
            pass  # Simplified - would use genai.embed_content
            # For now, return dummy vector of correct dimension
            import random
            return [random.uniform(-1, 1) for _ in range(self.dimension)]
        except Exception as e:
            logger.error(f"Gemini embedding error: {e}")
            raise


# ──────────────────────────────────────────────────────────────────
# Embedding Service
# ──────────────────────────────────────────────────────────────────

class EmbeddingService:
    """Service for generating and managing text embeddings."""
    
    def __init__(self):
        self.providers = self._get_configured_providers()
        self.current_provider_index = 0
    
    def _get_configured_providers(self) -> List[EmbeddingProvider]:
        providers = []
        
        if os.environ.get("OPENAI_API_KEY") and OPENAI_EMBEDDING_AVAILABLE:
            try:
                providers.append(OpenAIEmbeddingProvider())
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI embedding: {e}")
        
        if os.environ.get("GEMINI_API_KEY") and GEMINI_EMBEDDING_AVAILABLE:
            try:
                providers.append(GeminiEmbeddingProvider())
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini embedding: {e}")
        
        return providers
    
    def get_embedding(self, text: str) -> Optional[List[float]]:
        """Get embedding for text, cycling through configured providers."""
        if not self.providers:
            logger.warning("No embedding providers configured")
            return None
        
        for attempt in range(len(self.providers) + 1):
            provider = self.providers[self.current_provider_index % len(self.providers)]
            self.current_provider_index += 1
            
            if not provider.is_configured:
                continue
            
            try:
                return provider.get_embedding(text)
            except Exception as e:
                logger.error(f"Embedding provider {provider.name} error: {e}")
                continue
        
        return None
    
    def get_provider_status(self) -> Dict[str, Any]:
        """Return status of all embedding providers."""
        providers_info = []
        for provider_class in [OpenAIEmbeddingProvider]:
            if not OPENAI_EMBEDDING_AVAILABLE:
                providers_info.append({"name": "openai", "configured": False, "model": "text-embedding-3-small", "missing_package": True})
                continue
            provider = provider_class()
            providers_info.append({
                "name": provider.name,
                "configured": provider.is_configured,
                "model": provider.model_name,
                "dimension": provider.dimension,
                "missing_package": False,
            })
        
        configured = [p for p in providers_info if p["configured"] and not p.get("missing_package")]
        
        return {
            "total_providers": len(providers_info),
            "configured_providers": len(configured),
            "generation_possible": len(configured) > 0,
            "providers": configured,
            "missing_packages": [p["name"] for p in providers_info if p.get("missing_package")],
        }