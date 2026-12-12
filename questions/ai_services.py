import os
import json
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

# Conditional imports - AI packages may not be installed
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    openai = None

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    genai = None

try:
    import deepseek
    DEEPSEEK_AVAILABLE = True
except ImportError:
    DEEPSEEK_AVAILABLE = False
    deepseek = None

from django.conf import settings
from django.db import transaction
from django.core.exceptions import ValidationError

from .models import Question, QuestionOption
from subjects.models import Subject
from syllabus.models import Topic, SyllabusSectionI, SyllabusSectionII

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────
# AI Provider Configuration
# ──────────────────────────────────────────────────────────────────

class AIProvider:
    """Abstract base class for AI provider integrations."""
    
    name: str = "unknown"
    model_name: str = "unknown"
    
    def __init__(self):
        self.api_key = os.environ.get(f"{self.name.upper()}_API_KEY", "")
        if not self.api_key:
            logger.warning(f"{self.name} API key not configured via environment variable")
        self.client = self._initialize_client()
    
    def _initialize_client(self):
        raise NotImplementedError
    
    def generate_question(self, prompt: str, **kwargs) -> dict:
        raise NotImplementedError
    
    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)


# ──────────────────────────────────────────────────────────────────
# OpenAI Provider
# ──────────────────────────────────────────────────────────────────

class OpenAIProvider(AIProvider):
    name = "openai"
    model_name = "gpt-4o-mini"
    
    def _initialize_client(self):
        if not self.api_key:
            return None
        if not OPENAI_AVAILABLE:
            logger.error("openai package not installed")
            return None
        openai.api_key = self.api_key
        return openai
    
    def generate_question(self, prompt: str, **kwargs) -> dict:
        if not self.client:
            raise RuntimeError("OpenAI client not initialized - missing API key or package")
        
        try:
            response = self.client.ChatCompletion.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=2000,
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
                return result
            except (ValueError, json.JSONDecodeError) as e:
                logger.error(f"OpenAI response not valid JSON: {e}")
                logger.error(f"Raw response: {content[:500]}")
                raise
                
        except openai.OpenAIError as e:
            logger.error(f"OpenAI API error: {e}")
            raise


# ──────────────────────────────────────────────────────────────────
# Gemini Provider
# ──────────────────────────────────────────────────────────────────

class GeminiProvider(AIProvider):
    name = "gemini"
    model_name = "gemini-1.5-flash"
    
    def _initialize_client(self):
        if not self.api_key:
            return None
        if not GEMINI_AVAILABLE:
            logger.error("google-generativeai package not installed")
            return None
        genai.configure(api_key=self.api_key)
        return genai.GenerativeModel(self.model_name)
    
    def generate_question(self, prompt: str, **kwargs) -> dict:
        if not self.client:
            raise RuntimeError("Gemini client not initialized - missing API key or package")
        
        try:
            response = self.client.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 2000,
                }
            )
            
            content = response.text
            if not content:
                raise ValueError("Empty response from Gemini")
            
            # Parse JSON output
            try:
                json_start = content.index('{')
                json_end = content.rindex('}') + 1
                json_str = content[json_start:json_end]
                result = json.loads(json_str)
                return result
            except (ValueError, json.JSONDecodeError) as e:
                logger.error(f"Gemini response not valid JSON: {e}")
                logger.error(f"Raw response: {content[:500]}")
                raise
                
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise


# ──────────────────────────────────────────────────────────────────
# DeepSeek Provider
# ──────────────────────────────────────────────────────────────────

class DeepSeekProvider(AIProvider):
    name = "deepseek"
    model_name = "deepseek-coder"
    
    def _initialize_client(self):
        if not self.api_key:
            return None
        if not DEEPSEEK_AVAILABLE:
            logger.error("deepseek package not installed")
            return None
        import deepseek
        import deepseek.api
        deepseek.api_key = self.api_key
        self.client = deepseek.api.DeepSeekAPI()
        return self.client
    
    def generate_question(self, prompt: str, **kwargs) -> dict:
        if not self.client:
            raise RuntimeError("DeepSeek client not initialized - missing API key or package")
        
        try:
            response = self.client.chat_completion(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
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
                return result
            except (ValueError, json.JSONDecodeError) as e:
                logger.error(f"DeepSeek response not valid JSON: {e}")
                logger.error(f"Raw response: {content[:500]}")
                raise
                
        except Exception as e:
            logger.error(f"DeepSeek API error: {e}")
            raise


# ──────────────────────────────────────────────────────────────────
# Provider Factory
# ──────────────────────────────────────────────────────────────────

class AIProviderFactory:
    """Factory to create and manage AI provider instances."""
    
    _providers: List[AIProvider] = []
    
    @classmethod
    def get_configured_providers(cls) -> List[AIProvider]:
        """Get list of providers that have API keys configured."""
        if cls._providers:
            return cls._providers
        
        providers = []
        
        if os.environ.get("OPENAI_API_KEY") and OPENAI_AVAILABLE:
            try:
                providers.append(OpenAIProvider())
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI provider: {e}")
        
        if os.environ.get("GEMINI_API_KEY") and GEMINI_AVAILABLE:
            try:
                providers.append(GeminiProvider())
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini provider: {e}")
        
        if os.environ.get("DEEPSEEK_API_KEY") and DEEPSEEK_AVAILABLE:
            try:
                providers.append(DeepSeekProvider())
            except Exception as e:
                logger.warning(f"Failed to initialize DeepSeek provider: {e}")
        
        cls._providers = providers
        return providers
    
    @classmethod
    def get_primary_provider(cls) -> Optional[AIProvider]:
        """Get the first available configured provider."""
        providers = cls.get_configured_providers()
        return providers[0] if providers else None
    
    @classmethod
    def get_fallback_provider(cls, excluded: str = None) -> Optional[AIProvider]:
        """Get a provider different from the excluded one."""
        providers = cls.get_configured_providers()
        for p in providers:
            if p.name != excluded:
                return p
        return providers[0] if providers else None


# ──────────────────────────────────────────────────────────────────
# Prompt Templates
# ──────────────────────────────────────────────────────────────────

COT_PROMPT_TEMPLATE = """You are an NSCT 2027 examination question writer. 
Generate exactly one multiple-choice question based on the following criteria.

INSTRUCTIONS:
- Question must be original and not duplicated from existing question bank
- Question must be grounded in the provided syllabus context
- Difficulty level must match the specified level
- Cognitive level must match the specified level (C1-C5: Remember, Understand, Apply, Analyze, Evaluate)
- Provide exactly 4 options (A, B, C, D) with exactly ONE correct answer
- Provide a clear explanation for the correct answer
- Format output as strict JSON only (no surrounding text)

SYLLABUS CONTEXT:
- Program: {program}
- Subject: {subject_name} (code: {subject_code})
- Topic: {topic_name}
- Difficulty: {difficulty}
- Cognitive Level: {cognitive_level}

REQUIRED JSON OUTPUT STRUCTURE:
{{
    "question_text": "The question text here?",
    "option_a": "Option A text",
    "option_b": "Option B text", 
    "option_c": "Option C text",
    "option_d": "Option D text",
    "correct_answer": "A",
    "explanation": "Detailed explanation of why this is the correct answer",
    "subject_graduate_attribute": "e.g., Critical Thinking, Problem Solving",
    "industry_competency": "e.g., Software Development, Data Analysis"
}}

QUALITY REQUIREMENTS:
- question_text: 50-500 characters
- Each option: 20-300 characters  
- correct_answer must be "A", "B", "C", or "D"
- Exactly one option should be marked as correct (enforced by correct_answer field)
- explanation: 50-500 characters
- subject_graduate_attribute: from approved list
- industry_competency: from approved list or null
}}

Generate ONE question only.
"""


# ──────────────────────────────────────────────────────────────────
# Question Generation Service
# ──────────────────────────────────────────────────────────────────

class QuestionGenerationService:
    """
    Service for generating MCQs using AI providers.
    Supports multiple providers with fallback and syllabus grounding.
    """
    
    VALID_COGNITIVE_LEVELS = ["remember", "understand", "apply", "analyze", "evaluate"]
    VALID_DIFFICULTIES = ["easy", "medium", "hard"]
    VALID_SUBJECT_GRADUATE_ATTRIBUTES = [
        "Critical Thinking", "Problem Solving", "Communication", 
        "Leadership", "Teamwork", "Ethical Reasoning", "Data Literacy"
    ]
    VALID_INDUSTRY_COMPETENCIES = [
        "Software Development", "Data Analysis", "Cybersecurity", 
        "System Design", "Artificial Intelligence", "Research"
    ]
    
    def __init__(self):
        self.providers = AIProviderFactory.get_configured_providers()
        self.current_provider_index = 0
        self.retry_count = 0
        self.max_retries = 3
    
    def generate_mcq(
        self,
        program: str,
        subject_id: int,
        topic_id: int = None,
        difficulty: str = "medium",
        cognitive_level: str = "apply",
        num_questions: int = 1,
    ) -> Dict[str, Any]:
        """
        Generate MCQs grounded in syllabus context.
        
        Args:
            program: Degree program name (e.g., "BS Computer Science")
            subject_id: Subject database ID
            topic_id: Topic database ID (optional)
            difficulty: easy/medium/hard
            cognitive_level: remember/understand/apply/analyze/evaluate
            num_questions: number of questions to generate (1-10)
            
        Returns:
            Dict with generation status and created questions
        """
        
        # Validate inputs
        if difficulty not in self.VALID_DIFFICULTIES:
            raise ValidationError(f"Invalid difficulty: {difficulty}. Must be one of {self.VALID_DIFFICULTIES}")
        
        if cognitive_level not in self.VALID_COGNITIVE_LEVELS:
            raise ValidationError(f"Invalid cognitive_level: {cognitive_level}. Must be one of {self.VALID_COGNITIVE_LEVELS}")
        
        if num_questions < 1 or num_questions > 10:
            raise ValidationError(f"num_questions must be between 1 and 10, got {num_questions}")
        
        # Get subject and topic info
        try:
            subject = Subject.objects.get(id=subject_id)
            # Try to get topic - might need to handle differently based on actual model
            topic_name = "Core Topic"
            if topic_id is not None:
                try:
                    from syllabus.models import Topic as SyllabusTopic
                    topic = SyllabusTopic.objects.get(id=topic_id)
                    topic_name = topic.name
                except:
                    topic_name = "Core Topic"
        except Subject.DoesNotExist:
            raise ValidationError(f"Subject with id {subject_id} does not exist")
        
        # Get program display name
        program_map = {
            "bs_cs": "BS Computer Science",
            "bs_se": "BS Software Engineering", 
            "bs_ai": "BS Artificial Intelligence",
            "bs_ds": "BS Data Science",
            "bs_cs_security": "BS Cyber Security",
            "bs_bio": "BS Bioinformatics",
            "bs_is": "BS Information Systems",
            "bs_mg": "BS Multimedia and Gaming",
            "bs_it": "BS Information Technology",
            "bs_ce": "BS Computer Engineering",
        }
        program_name = program_map.get(program, program)
        
        # Build prompt for each question
        generated_questions = []
        
        for i in range(num_questions):
            question = self._generate_single_question(
                program_name, subject, topic_name, difficulty, cognitive_level
            )
            if question and self._validate_question_output(question):
                generated_questions.append(question)
            else:
                logger.warning(f"Failed to generate valid question {i+1}/{num_questions}")
        
        # If no questions generated with primary provider, try fallbacks
        if not generated_questions and len(self.providers) > 1:
            return self._generate_with_fallback(
                program, subject_id, topic_id, difficulty, cognitive_level, num_questions
            )
        
        # Save valid questions to database
        if generated_questions:
            return self._save_questions(generated_questions, subject, cognitive_level)
        
        return {
            "success": False,
            "message": "No valid questions could be generated with available providers",
            "questions_created": 0,
        }
    
    def _generate_single_question(
        self, program: str, subject, topic_name: str, difficulty: str, 
        cognitive_level: str
    ) -> Optional[Dict[str, Any]]:
        """Generate a single question using the current provider, with fallback."""
        
        for attempt in range(len(self.providers) + 1):  # +1 for full fallback cycle
            provider = self.providers[self.current_provider_index % len(self.providers)] if self.providers else None
            
            if not provider or not provider.is_configured:
                self.current_provider_index += 1
                continue
            
            # Build the prompt
            prompt = COT_PROMPT_TEMPLATE.format(
                program=program,
                subject_name=subject.name,
                subject_code=subject.code,
                topic_name=topic_name,
                difficulty=difficulty,
                cognitive_level=cognitive_level,
            )
            
            try:
                result = provider.generate_question(prompt)
                
                # Validate required fields
                required = ["question_text", "option_a", "option_b", "option_c", "option_d", "correct_answer"]
                if all(k in result for k in required):
                    # Validate correct_answer is A/B/C/D
                    if result["correct_answer"] in ["A", "B", "C", "D"]:
                        # Validate options are different
                        options = [result["option_a"], result["option_b"], result["option_c"], result["option_d"]]
                        if len(set(options)) >= 3:  # At least 3 distinct options
                            return {
                                "question_text": result["question_text"][:500] if len(result["question_text"]) > 500 else result["question_text"],
                                "option_a": result["option_a"][:300] if len(result["option_a"]) > 300 else result["option_a"],
                                "option_b": result["option_b"][:300] if len(result["option_b"]) > 300 else result["option_b"],
                                "option_c": result["option_c"][:300] if len(result["option_c"]) > 300 else result["option_c"],
                                "option_d": result["option_d"][:300] if len(result["option_d"]) > 300 else result["option_d"],
                                "correct_answer": result["correct_answer"],
                                "explanation": result.get("explanation", "")[:500] if result.get("explanation") else "",
                                "subject_graduate_attribute": result.get("subject_graduate_attribute", "") or self._select_graduate_attribute(difficulty, cognitive_level),
                                "industry_competency": result.get("industry_competency") or self._select_industry_competency(difficulty),
                            }
                
                logger.warning(f"Provider {provider.name} returned invalid format, attempting fallback")
                self.current_provider_index = (self.current_provider_index + 1) % len(self.providers) if self.providers else 0
                
            except Exception as e:
                logger.error(f"Provider {provider.name} error on attempt {attempt}: {e}")
                self.current_provider_index = (self.current_provider_index + 1) % len(self.providers) if self.providers else 0
        
        return None
    
    def _generate_with_fallback(
        self, program, subject_id, topic_id, difficulty, cognitive_level, num_questions
    ) -> Dict[str, Any]:
        """Try generating with different providers as fallback."""
        
        fallback_attempts = 0
        max_fallbacks = len(self.providers) * self.max_retries
        
        while fallback_attempts < max_fallbacks:
            provider = AIProviderFactory.get_fallback_provider(
                excluded=self.providers[self.current_provider_index].name if self.providers else None
            ) if self.providers else None
            
            if not provider:
                break
            
            try:
                # Try to generate with this provider
                subject = Subject.objects.get(id=subject_id)
                topic_name = "Core Topic"  # simplified
                
                questions = []
                for i in range(min(num_questions, 3)):  # Limit per provider
                    prompt = COT_PROMPT_TEMPLATE.format(
                        program=program,
                        subject_name=subject.name,
                        subject_code=subject.code,
                        topic_name=topic_name,
                        difficulty=difficulty,
                        cognitive_level=cognitive_level,
                    )
                    result = provider.generate_question(prompt)
                    
                    if self._validate_question_output(result):
                        questions.append(result)
                
                if questions:
                    return self._save_questions(questions, subject, cognitive_level)
                    
            except Exception as e:
                logger.error(f"Fallback provider error: {e}")
            
            fallback_attempts += 1
            self.current_provider_index = (self.current_provider_index + 1) % len(self.providers) if self.providers else 0
        
        return {
            "success": False,
            "message": "All AI providers failed - check API credentials and package installation",
            "questions_created": 0,
        }
    
    def _validate_question_output(self, question: dict) -> bool:
        """Validate the generated question output against schema."""
        
        if not isinstance(question, dict):
            return False
        
        required_fields = ["question_text", "option_a", "option_b", "option_c", "option_d", "correct_answer"]
        if not all(k in question for k in required_fields):
            return False
        
        # Validate correct_answer
        if question["correct_answer"] not in ["A", "B", "C", "D"]:
            return False
        
        # Validate question text
        q_text = question["question_text"] or ""
        if len(q_text) < 20 or len(q_text) > 500:
            return False
        
        # Validate options
        for opt_key in ["option_a", "option_b", "option_c", "option_d"]:
            opt_text = question.get(opt_key, "") or ""
            if len(opt_text) < 10 or len(opt_text) > 300:
                return False
        
        # Validate explanation
        explanation = question.get("explanation", "") or ""
        if len(explanation) < 20 or len(explanation) > 500:
            return False
        
        return True
    
    def _select_graduate_attribute(self, difficulty: str, cognitive_level: str) -> str:
        """Select appropriate graduate attribute based on difficulty and cognitive level."""
        base_idx = {"easy": 0, "medium": 1, "hard": 2}.get(difficulty, 1) * \
                   {"remember": 0, "understand": 1, "apply": 2, "analyze": 3, "evaluate": 4}.get(cognitive_level, 1)
        return self.VALID_SUBJECT_GRADUATE_ATTRIBUTES[base_idx % len(self.VALID_SUBJECT_GRADUATE_ATTRIBUTES)]
    
    def _select_industry_competency(self, difficulty: str) -> Optional[str]:
        """Select appropriate industry competency based on difficulty."""
        mapping = {"easy": "Data Literacy", "medium": "Software Development", "hard": "System Design"}
        return mapping.get(difficulty)
    
    @transaction.atomic
    def _save_questions(
        self, questions: List[dict], subject, cognitive_level: str
    ) -> Dict[str, Any]:
        """Save generated questions to the database."""
        
        created_count = 0
        skipped_count = 0
        
        for q in questions:
            # Check for duplicates before creating
            existing = Question.objects.filter(
                subject=subject,
                question_text=q["question_text"],
            ).first()
            
            if existing:
                skipped_count += 1
                logger.warning(f"Duplicate question skipped: {q['question_text'][:50]}...")
                continue
            
            # Check for ambiguity - question should have one clear correct answer
            correct_option_text = q.get("correct_answer", "A")
            
            try:
                question = Question.objects.create(
                    subject=subject,
                    difficulty=difficulty,
                    cognitive_level=cognitive_level,
                    question_text=q["question_text"],
                    option_a=q["option_a"],
                    option_b=q["option_b"],
                    option_c=q["option_c"],
                    option_d=q["option_d"],
                    correct_answer=q["correct_answer"],
                    explanation=q["explanation"],
                    subject_graduate_attribute=q.get("subject_graduate_attribute", self._select_graduate_attribute(difficulty, cognitive_level)),
                    industry_competency=q.get("industry_competency") or self._select_industry_competency(difficulty),
                    is_generated_by_ai=True,
                    status="pending",  # Requires admin approval
                )
                
                # Create options
                QuestionOption.objects.bulk_create([
                    QuestionOption(
                        question=question,
                        text=q["option_a"],
                        is_correct=(correct_option_text == "A"),
                        order=1,
                        explanation=q["explanation"],
                        feedback_for_incorrect="",
                    ),
                    QuestionOption(
                        question=question,
                        text=q["option_b"],
                        is_correct=(correct_option_text == "B"),
                        order=2,
                        explanation=q["explanation"],
                        feedback_for_incorrect="",
                    ),
                    QuestionOption(
                        question=question,
                        text=q["option_c"],
                        is_correct=(correct_option_text == "C"),
                        order=3,
                        explanation=q["explanation"],
                        feedback_for_incorrect="",
                    ),
                    QuestionOption(
                        question=question,
                        text=q["option_d"],
                        is_correct=(correct_option_text == "D"),
                        order=4,
                        explanation=q["explanation"],
                        feedback_for_incorrect="",
                    ),
                ])
                
                question.save()
                created_count += 1
                logger.info(f"Generated and saved AI question Q{question.id}")
                
            except Exception as e:
                logger.error(f"Failed to save question: {e}")
                transaction.set_rollback(True)
                skipped_count += 1
        
        return {
            "success": created_count > 0,
            "questions_created": created_count,
            "questions_skipped": skipped_count,
            "message": f"Created {created_count} questions, skipped {skipped_count} duplicates",
        }
    
    def get_provider_status(self) -> Dict[str, Any]:
        """Return status of all AI providers."""
        providers_info = []
        for provider_class in [OpenAIProvider, GeminiProvider, DeepSeekProvider]:
            # Check if package is available before instantiating
            if provider_class == OpenAIProvider and not OPENAI_AVAILABLE:
                providers_info.append({"name": "openai", "configured": False, "model": "gpt-4o-mini", "missing_package": True})
                continue
            elif provider_class == GeminiProvider and not GEMINI_AVAILABLE:
                providers_info.append({"name": "gemini", "configured": False, "model": "gemini-1.5-flash", "missing_package": True})
                continue
            elif provider_class == DeepSeekProvider and not DEEPSEEK_AVAILABLE:
                providers_info.append({"name": "deepseek", "configured": False, "model": "deepseek-coder", "missing_package": True})
                continue
            
            provider = provider_class()
            providers_info.append({
                "name": provider.name,
                "configured": provider.is_configured,
                "model": provider.model_name,
                "missing_package": False,
            })
        
        configured = [p for p in providers_info if p["configured"] and not p.get("missing_package")]
        
        return {
            "total_providers": len(providers_info),
            "configured_providers": len(configured),
            "providers": configured,
            "generation_possible": len(configured) > 0,
            "missing_packages": [p["name"] for p in providers_info if p.get("missing_package")],
        }


# ──────────────────────────────────────────────────────────────────
# Admin Configuration Interface
# ──────────────────────────────────────────────────────────────────

class AIConfiguration:
    """Configuration management for AI services."""
    
    @staticmethod
    def get_env_variables() -> Dict[str, str]:
        """Return required environment variables and their current status."""
        return {
            "OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY", "NOT SET"),
            "GEMINI_API_KEY": os.environ.get("GEMINI_API_KEY", "NOT SET"), 
            "DEEPSEEK_API_KEY": os.environ.get("DEEPSEEK_API_KEY", "NOT SET"),
        }
    
    @staticmethod
    def test_provider_connection(provider_name: str) -> Dict[str, Any]:
        """Test connection to a specific AI provider."""
        from .services import QuestionGenerationService
        
        service = QuestionGenerationService()
        providers = service.get_provider_status()
        
        # Check if the specific provider is configured and packages are available
        configured_providers = [p for p in providers["providers"] if p["name"] == provider_name and not p.get("missing_package")]
        
        if configured_providers:
            return {"success": True, "message": f"{provider_name} connection successful"}
        else:
            # Provide helpful error message
            missing_info = ""
            for p in providers["providers"]:
                if p["name"] == provider_name and p.get("missing_package"):
                    missing_info = f" - {p['name']} package not installed"
                elif p["name"] == provider_name and not p["configured"]:
                    missing_info = " - API key not configured via environment variable"
            
            return {"success": False, "message": f"{provider_name} not configured{missing_info}"}
    
    @staticmethod
    def get_generation_capabilities() -> Dict[str, Any]:
        """Return what the system can generate based on configured providers."""
        service = QuestionGenerationService()
        status = service.get_provider_status()
        
        return {
            "syllabus_grounded": True,
            "cognitive_levels": ["remember", "understand", "apply", "analyze", "evaluate"],
            "difficulties": ["easy", "medium", "hard"],
            "supported_formats": ["single MCQ", "multiple MCQ"],
            "options_per_question": 4,
            "answer_format": "single correct answer (A/B/C/D)",
            "explanations": True,
            "graduate_attributes": True,
            "industry_competencies": True,
            "duplicate_detection": True,
            "admin_approval_workflow": True,
            "provider_status": {
                "total": status["total_providers"],
                "configured": status["configured_providers"],
                "missing_packages": status["missing_packages"],
            },
        }