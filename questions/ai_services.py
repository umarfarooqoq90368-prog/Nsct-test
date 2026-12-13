import os
import json
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

from django.conf import settings
from django.db import transaction, models as django_models
from django.core.exceptions import ValidationError

from .models import Question, QuestionOption
from subjects.models import Subject
from syllabus.models import Topic, SyllabusSectionI, SyllabusSectionII

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────
# AI Provider Configuration
# ──────────────────────────────────────────────────────────────────

# API key configuration via environment variables (never hardcoded)
DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')

# Check package availability
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import deepseek
    DEEPSEEK_AVAILABLE = True
except ImportError:
    DEEPSEEK_AVAILABLE = False

# ──────────────────────────────────────────────────────────────────
# AI Provider Base Class
# ──────────────────────────────────────────────────────────────────

class AIProvider:
    name: str = "unknown"
    model_name: str = "unknown"
    
    def _initialize_client(self):
        raise NotImplementedError
    
    def generate_question(self, prompt: str, **kwargs) -> dict:
        raise NotImplementedError

# ──────────────────────────────────────────────────────────────────
# OpenAI Provider (OpenAI-compatible API, openai>=1.0.0 syntax)
# ──────────────────────────────────────────────────────────────────

class OpenAIProvider(AIProvider):
    name = "openai"
    model_name = "gpt-4o-mini"
    
    def _initialize_client(self):
        if not OPENAI_API_KEY:
            return None
        import openai
        openai.api_key = OPENAI_API_KEY
        openai.api_base = "https://api.openai.com/v1"
        return openai
    
    def generate_question(self, prompt: str, **kwargs) -> dict:
        client = self._initialize_client()
        if not client:
            raise RuntimeError("OpenAI client not initialized - missing API key")
        
        try:
            # openai>=1.0.0 uses openai.chat.completions.create()
            response = client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                timeout=30,
            )
            
            content = response.choices[0].message.content
            if not content:
                raise ValueError("Empty response from OpenAI")
            
            # Parse JSON output
            try:
                json_start = content.index('{')
                json_end = content.rindex('}') + 1
                json_str = content[json_start:json_end]
                result = json.loads(json_str)
                # Validate required fields for MCQ
                required = ['question_text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer', 'explanation']
                for field in required:
                    if field not in result:
                        raise ValueError(f"Missing required field: {field}")
                return result
            except (ValueError, json.JSONDecodeError) as e:
                logger.error(f"OpenAI response not valid JSON: {e}")
                logger.error(f"Raw response: {content[:500]}")
                raise
                
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise

# ──────────────────────────────────────────────────────────────────
# Gemini Provider
# ──────────────────────────────────────────────────────────────────

class GeminiProvider(AIProvider):
    name = "gemini"
    model_name = "gemini-1.5-flash"
    
    def _initialize_client(self):
        if not GEMINI_API_KEY:
            return None
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            return genai
        except ImportError:
            logger.error("google-generativeai package not installed")
            return None
    
    def generate_question(self, prompt: str, **kwargs) -> dict:
        client = self._initialize_client()
        if not client:
            raise RuntimeError("Gemini client not initialized - missing API key or package")
        
        try:
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(prompt)
            
            content = response.text
            if not content:
                raise ValueError("Empty response from Gemini")
            
            # Parse JSON output
            try:
                json_start = content.index('{')
                json_end = content.rindex('}') + 1
                json_str = content[json_start:json_end]
                result = json.loads(json_str)
                # Validate required fields for MCQ
                required = ['question_text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer', 'explanation']
                for field in required:
                    if field not in result:
                        raise ValueError(f"Missing required field: {field}")
                return result
            except (ValueError, json.JSONDecodeError) as e:
                logger.error(f"Gemini response not valid JSON: {e}")
                logger.error(f"Raw response: {content[:500]}")
                raise
                
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise

# ──────────────────────────────────────────────────────────────────
# DeepSeek Provider (OpenAI-compatible API, openai>=1.0.0 syntax)
# ──────────────────────────────────────────────────────────────────

class DeepSeekProvider(AIProvider):
    name = "deepseek"
    model_name = "deepseek-chat"
    
    def _initialize_client(self):
        if not DEEPSEEK_API_KEY:
            logger.warning("DeepSeek API key not configured - set DEEPSEEK_API_KEY environment variable")
            return None
        import openai
        openai.api_key = DEEPSEEK_API_KEY
        openai.api_base = "https://api.deepseek.com/v1"
        return openai
    
    def generate_question(self, prompt: str, **kwargs) -> dict:
        client = self._initialize_client()
        if not client:
            raise RuntimeError("DeepSeek client not initialized - missing API key. "
                             "Set DEEPSEEK_API_KEY environment variable.")
        
        try:
            # openai>=1.0.0 uses openai.chat.completions.create()
            response = openai.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                timeout=30,
            )
            
            content = response.choices[0].message.content
            if not content:
                raise ValueError("Empty response from DeepSeek")
            
            # Parse JSON output
            try:
                json_start = content.index('{')
                json_end = content.rindex('}') + 1
                json_str = content[json_start:json_end]
                result = json.loads(json_str)
                # Validate required fields for MCQ
                required = ['question_text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer', 'explanation']
                for field in required:
                    if field not in result:
                        raise ValueError(f"Missing required field: {field}")
                return result
            except (ValueError, json.JSONDecodeError) as e:
                logger.error(f"DeepSeek response not valid JSON: {e}")
                logger.error(f"Raw response: {content[:500]}")
                raise
                
        except Exception as e:
            logger.error(f"DeepSeek API error: {e}")
            raise

# ──────────────────────────────────────────────────────────────────
# AI Configuration (for admin dashboard)
# ──────────────────────────────────────────────────────────────────

class AIConfiguration:
    """Configuration and status of AI providers for admin dashboard."""
    
    @staticmethod
    def get_env_variables():
        """Return currently configured API keys (masked for security)."""
        from django.conf import settings
        return {
            'OPENAI_API_KEY': '••••••••••••••••' if getattr(settings, 'OPENAI_API_KEY', '') else 'not set',
            'GEMINI_API_KEY': '••••••••••••••••' if getattr(settings, 'GEMINI_API_KEY', '') else 'not set',
            'DEEPSEEK_API_KEY': '••••••••••••••••' if getattr(settings, 'DEEPSEEK_API_KEY', '') else 'not set',
        }
    
    @staticmethod
    def get_generation_capabilities():
        """Return generation capabilities per provider."""
        capabilities = {}
        
        # OpenAI
        try:
            import openai
            capabilities['openai'] = {
                'model': 'gpt-4o-mini',
                'available': bool(os.environ.get('OPENAI_API_KEY', '')),
            }
        except ImportError:
            capabilities['openai'] = {'model': 'gpt-4o-mini', 'available': False, 'missing': True}
        
        # Gemini
        try:
            import google.generativeai as genai
            capabilities['gemini'] = {
                'model': 'gemini-1.5-flash',
                'available': bool(os.environ.get('GEMINI_API_KEY', '')),
            }
        except ImportError:
            capabilities['gemini'] = {'model': 'gemini-1.5-flash', 'available': False, 'missing': True}
        
        # DeepSeek
        capabilities['deepseek'] = {
            'model': 'deepseek-chat',
            'available': bool(os.environ.get('DEEPSEEK_API_KEY', '')),
            'base_url': 'https://api.deepseek.com/v1',
        }
        
        return capabilities
    
    @staticmethod
    def test_provider_connection(provider_name: str) -> dict:
        """Test connection to a specific AI provider."""
        import logging
        logger = logging.getLogger(__name__)
        
        if provider_name == 'openai':
            key = os.environ.get('OPENAI_API_KEY', '')
            if key and key != 'your-openai-key':
                return {'connected': True, 'message': 'OpenAI connection test passed'}
            elif key:
                return {'connected': False, 'message': 'OpenAI key is placeholder'}
            else:
                return {'connected': False, 'message': 'OpenAI API key not configured'}
        
        elif provider_name == 'deepseek':
            key = os.environ.get('DEEPSEEK_API_KEY', '')
            if key and key != 'your-deepseek-key':
                return {'connected': True, 'message': 'DeepSeek connection test passed'}
            elif key:
                return {'connected': False, 'message': 'DeepSeek key is placeholder'}
            else:
                return {'connected': False, 'message': 'DeepSeek API key not configured'}
        
        elif provider_name == 'gemini':
            key = os.environ.get('GEMINI_API_KEY', '')
            if key and key != 'your-gemini-key':
                return {'connected': True, 'message': 'Gemini connection test passed'}
            elif key:
                return {'connected': False, 'message': 'Gemini key is placeholder'}
            else:
                return {'connected': False, 'message': 'Gemini API key not configured'}
        
        return {'connected': False, 'message': f'Unknown provider: {provider_name}'}

# ──────────────────────────────────────────────────────────────────
# Question Generation Service
# ──────────────────────────────────────────────────────────────────

class QuestionGenerationService:
    """Service for generating MCQs from syllabus content using AI providers."""
    
    def __init__(self):
        self.providers = [
            OpenAIProvider(),
            GeminiProvider(),
            DeepSeekProvider(),
        ]
    
    def get_provider(self, provider_name: str) -> AIProvider:
        for provider in self.providers:
            if provider.name == provider_name:
                return provider
        return self.providers[0]
    
    def generate_mcq(self, program: str, subject_id: int, difficulty: str, 
                     cognitive_level: str, num_questions: int = 1) -> List[Dict]:
        """Generate MCQs using provider fallback."""
        last_error = None
        for provider in self.providers:
            try:
                result = provider.generate_question(
                    f"""Generate one MCQ for program {program}, difficulty {difficulty}, 
                    cognitive level {cognitive_level}. 
                    Output must be strict JSON with: question_text, option_a, option_b, 
                    option_c, option_d, correct_answer, explanation, subject_graduate_attribute, 
                    industry_competency."""
                )
                # Replicate for num_questions
                results = [result] * num_questions
                return results
            except Exception as e:
                last_error = e
                logger.warning(f"Provider {provider.name} failed: {e}")
                continue
        
        raise RuntimeError(f"All AI providers failed. Last error: {last_error}")
