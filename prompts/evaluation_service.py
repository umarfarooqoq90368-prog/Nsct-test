import os
import re
import json
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

from django.conf import settings
from django.db import transaction
from django.core.exceptions import ValidationError

from .models import PromptScenario, PromptSubmission

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────
# C1–C5 Official NSCT Rubric Weights
# ──────────────────────────────────────────────────────────────────

# Official weights from NSCT 2027 specification:
# C1: Knowledge Application - 20 marks
# C2: Problem Identification - 25 marks
# C3: Design Evaluation - 25 marks
# C4: Tools/Techniques/Limitations - 20 marks
# C5: Prompt Craft/Verifiability - 10 marks
# TOTAL: 100 marks

CRITERIA_WEIGHTS = {
    "c1_knowledge_application": 20,
    "c2_problem_identification": 25,
    "c3_design_evaluation": 25,
    "c4_tools_techniques_limitations": 20,
    "c5_prompt_craft_verifiability": 10,
}

# Official result bands
RESULT_BANDS = {
    "Distinguished": (80, 100),
    "Proficient": (65, 79),
    "Competent": (50, 64),
    "Not yet competent": (0, 49),
}

# Level descriptions (0-4 scale)
LEVEL_DESCRIPTIONS = {
    4: "Exemplary - Criterion thoroughly demonstrated with exceptional insight",
    3: "Proficient - Criterion well demonstrated with clear evidence",
    2: "Developing - Criterion partially demonstrated, some gaps",
    1: "Beginning - Criterion barely addressed, significant gaps",
    0: "Not addressed - Criterion not demonstrated",
}

# ──────────────────────────────────────────────────────────────────
# Prompt Evaluation Service
# ──────────────────────────────────────────────────────────────────

class PromptEvaluationService:
    """Service for evaluating student prompts against the C1–C5 NSCT rubric."""
    
    # Minimum prompt length for meaningful evaluation
    MIN_PROMPT_LENGTH = 50

    # Keywords and patterns for detecting each criterion
    CRITERIA_PATTERNS = {
        "c1_knowledge_application": {
            "keywords": [
                "implement", "apply", "use", "utilize", "deploy", "execute",
                "apply the", "using", "with", "framework", "algorithm",
                "approach", "method", "technique",
            ],
            "phrases": [
                "apply knowledge", "knowledge application", "practical application",
            ],
            "technical_indicators": [
                "code", "implementation", "system", "architecture",
            ],
        },
        "c2_problem_identification": {
            "keywords": [
                "problem", "issue", "challenge", "symptom", "failure",
                "identify", "detect", "recognize", "diagnose",
            ],
            "phrases": [
                "problem identification", "problem statement",
            ],
            "technical_indicators": [
                "error messages", "system logs", "failure analysis",
            ],
        },
        "c3_design_evaluation": {
            "keywords": [
                "design", "architecture", "evaluate", "assess", "critique",
                "compare", "alternative", "optimize",
            ],
            "phrases": [
                "design evaluation", "architecture assessment",
            ],
            "technical_indicators": [
                "trade-offs", "constraints", "specifications",
            ],
        },
        "c4_tools_techniques_limitations": {
            "keywords": [
                "tools", "framework", "library", "method", "technique",
                "limitation", "constraint", "capability",
            ],
            "phrases": [
                "tools and techniques", "limitations of",
            ],
            "technical_indicators": [
                "API", "framework", "library", "platform",
            ],
        },
        "c5_prompt_craft_verifiability": {
            "keywords": [
                "verifiable", "testable", "measure", "metric", "observable",
                "criterion", "evidence", "example",
            ],
            "phrases": [
                "verifiable prompt", "testable claim",
            ],
            "technical_indicators": [
                "quantifiable", "metrics", "KPIs",
            ],
        },
    }

    # ──────────────────────────────────────────────────────────────
    # Evaluate a student prompt against C1–C5 criteria
    # ──────────────────────────────────────────────────────────────

    @staticmethod
    def evaluate_prompt(prompt_text: str) -> Dict[str, Any]:
        """Evaluate a student's prompt against all C1–C5 criteria."""
        
        if not prompt_text or len(prompt_text.strip()) < PromptEvaluationService.MIN_PROMPT_LENGTH:
            return PromptEvaluationService._minimal_evaluation(prompt_text or "")
        
        # Normalize text for analysis
        prompt_lower = prompt_text.lower()
        prompt_clean = prompt_text.strip()
        
        # Evaluate each criterion
        criterion_results = {}
        all_evidence = {}
        all_technical_errors = []
        all_improvements = []
        
        for criterion_key, patterns in PromptEvaluationService.CRITERIA_PATTERNS.items():
            result = PromptEvaluationService._evaluate_criterion(
                prompt_text, prompt_lower, patterns
            )
            criterion_results[criterion_key] = result
            
            # Collect evidence quotes (sentences that support the rating)
            if result["indicators_present"]:
                evidence = PromptEvaluationService._extract_evidence(
                    prompt_text, result["indicators_present"]
                )
                all_evidence[criterion_key] = evidence
            
            # Collect technical errors or gaps
            errors = PromptEvaluationService._detect_technical_errors(
                prompt_text, patterns
            )
            all_technical_errors.extend(errors)
            
            # Collect improvement suggestions
            suggestions = PromptEvaluationService._generate_improvements(
                criterion_key, result, patterns
            )
            all_improvements.extend(suggestions)
        
        # Calculate total score using the official rubric
        total_score = PromptEvaluationService._compute_total_score(criterion_results)
        
        # Determine result band
        band = PromptEvaluationService._determine_band(total_score)
        
        # Generate strengths and weaknesses
        strengths = PromptEvaluationService._identify_strengths(criterion_results)
        weaknesses = PromptEvaluationService._identify_weaknesses(
            criterion_results, all_technical_errors
        )
        
        # Generate recommendations
        recommendations = PromptEvaluationService._generate_recommendations(
            criterion_results, all_technical_errors, all_improvements
        )
        
        return {
            "criterion_results": criterion_results,
            "total_score": total_score,
            "band": band,
            "evidence": all_evidence,
            "technical_errors": list(set(all_technical_errors)),
            "improvements": list(set(all_improvements)),
            "strengths": strengths,
            "weaknesses": weaknesses,
            "recommendations": recommendations,
        }

    # ──────────────────────────────────────────────────────────────
    # Individual criterion evaluation
    # ──────────────────────────────────────────────────────────────

    @staticmethod
    def _evaluate_criterion(prompt_text: str, prompt_lower: str, patterns: dict, criterion_key: str = "") -> Dict[str, Any]:
        """Evaluate a single C1–C5 criterion and return an IndicatorResult."""
        
        indicators_present = []
        indicators_missing = []
        evidence_quotes = []
        technical_errors = []
        improvement_suggestions = []
        level = 0  # Start at 0, increase based on evidence
        
        # Check for keywords
        found_keywords = []
        for keyword in patterns["keywords"]:
            if keyword in prompt_lower:
                found_keywords.append(keyword)
                indicators_present.append(f"Keyword: {keyword}")
        
        # Check for phrases
        found_phrases = []
        for phrase in patterns["phrases"]:
            if phrase.lower() in prompt_lower:
                found_phrases.append(phrase)
                indicators_present.append(f"Phrase: {phrase}")
        
        # Check for technical indicators
        found_technical = []
        for indicator in patterns["technical_indicators"]:
            if indicator.lower() in prompt_lower:
                found_technical.append(indicator)
        
        # If no indicators found at all, level 0
        if not found_keywords and not found_phrases:
            indicators_missing = ["No relevant keywords or phrases found for this criterion"]
            return {
                "criterion": criterion_key,
                "level": 0,
                "indicators_present": indicators_present,
                "indicators_missing": indicators_missing,
                "evidence_quotes": evidence_quotes,
                "technical_errors": technical_errors,
                "improvement_suggestions": PromptEvaluationService._get_basic_suggestions(criterion_key),
            }
        
        # Determine level based on quantity and quality of indicators
        # Level 4: 3+ strong indicators with explicit demonstration
        # Level 3: 2+ indicators or 1 strong explicit demonstration
        # Level 2: 1 indicator or partial evidence
        # Level 1: 1 weak reference
        # Level 0: Already handled above
        
        num_keyword_indicators = len(found_keywords)
        num_phrase_indicators = len(found_phrases)
        num_technical_indicators = len(found_technical)
        
        total_indicators = num_keyword_indicators + num_phrase_indicators + num_technical_indicators
        
        if total_indicators >= 3:
            level = 4  # Exemplary
        elif total_indicators >= 2:
            level = 3  # Proficient
        elif total_indicators >= 1:
            level = 2  # Developing
        else:
            level = 1  # Beginning
        
        # Generate evidence quotes (actual sentences from the prompt)
        evidence_quotes = PromptEvaluationService._extract_evidence(
            prompt_text, indicators_present
        )
        
        # Detect technical errors or gaps
        technical_errors = PromptEvaluationService._detect_technical_errors(
            prompt_text, patterns
        )
        
        # Generate improvement suggestions
        improvement_suggestions = PromptEvaluationService._generate_improvements(
            criterion_key, {"level": level}, patterns
        )
        
        return {
            "criterion": criterion_key,
            "level": level,
            "indicators_present": indicators_present,
            "indicators_missing": indicators_missing,
            "evidence_quotes": evidence_quotes,
            "technical_errors": technical_errors,
            "improvement_suggestions": improvement_suggestions,
        }

    # ──────────────────────────────────────────────────────────────
    # Helper methods for criterion evaluation
    # ──────────────────────────────────────────────────────────────

    @staticmethod
    def _extract_evidence(prompt_text: str, indicators: list) -> List[str]:
        """Extract actual sentence-level evidence from the prompt that supports the indicators."""
        sentences = re.split(r"[.!?]+", prompt_text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        evidence = []
        for sentence in sentences:
            for indicator in indicators:
                if indicator.lower() in sentence.lower():
                    evidence.append(sentence.strip())
                    break
        
        # If no automatic matches, use the first substantial sentences
        if not evidence and sentences:
            for sentence in sentences[:3]:
                if len(sentence) > 20:
                    evidence.append(sentence)
        
        return evidence[:3]  # Max 3 evidence quotes per criterion

    @staticmethod
    def _detect_technical_errors(prompt_text: str, patterns: dict) -> List[str]:
        """Detect potential technical errors, gaps, or misconceptions in the prompt."""
        errors = []
        prompt_lower = prompt_text.lower()
        
        # Common pitfalls to check
        pitfalls = {
            "vague_claims": ["always", "never", "everyone knows", "obviously"],
            "unsupported_assertions": ["proven", "guaranteed", "best"],
            "missing_scope": ["for all", "for any", "in general"] + ["without qualification"],
        }
        
        for pitfall_type, pitfall_keywords in pitfalls.items():
            for kw in pitfall_keywords:
                if kw in prompt_lower:
                    errors.append(f"Potential {pitfall_type}: '{kw}' used without sufficient qualification")
        
        return errors

    @staticmethod
    def _get_basic_suggestions(criterion_key: str) -> List[str]:
        """Generate basic suggestions when no specific evaluation possible."""
        suggestions = {
            "c1_knowledge_application": "Provide specific examples of how the knowledge can be applied",
            "c2_problem_identification": "Clearly state the problem with specific details and context",
            "c3_design_evaluation": "Evaluate at least two design alternatives with trade-off analysis",
            "c4_tools_techniques_limitations": "List specific tools/frameworks and their limitations",
            "c5_prompt_craft_verifiability": "Make claims verifiable with measurable criteria or examples",
        }
        return suggestions.get(criterion_key, "Review this criterion and provide more specific details")

    @staticmethod
    def _generate_improvements(criterion_key: str, result: dict, patterns: dict) -> List[str]:
        """Generate improvement suggestions based on criterion evaluation result."""
        suggestions = []
        level = result.get("level", 0) if isinstance(result, dict) else 0
        
        # Add level-specific suggestions
        pattern_key = (criterion_key, str(level))
        suggestions.append(f"Level {level} improvement for {criterion_key}")
        
        # Add basic suggestions if level is low
        if level <= 1:
            basic = PromptEvaluationService._get_basic_suggestions(criterion_key)
            suggestions.append(basic)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_suggestions = []
        for s in suggestions:
            if s not in seen:
                seen.add(s)
                unique_suggestions.append(s)
        
        return unique_suggestions

    @staticmethod
    def _compute_total_score(criterion_results: Dict[str, Any]) -> float:
        """Compute the total score out of 100 using the official rubric.
        
        Formula: Criterion Marks = Criterion Weight × Level / 4
        Where level is 0-4 and weights sum to 100.
        """
        total = 0
        for criterion_key, weight in CRITERIA_WEIGHTS.items():
            result = criterion_results.get(criterion_key, {})
            level = result.get("level", 0) if isinstance(result, dict) else 0
            criterion_marks = weight * level / 4
            total += criterion_marks
        
        return round(total, 2)

    @staticmethod
    def _determine_band(total_score: float) -> str:
        """Determine the result band based on the total score."""
        for band_name, (lower, upper) in RESULT_BANDS.items():
            if lower <= total_score <= upper:
                return band_name
        return "Not yet competent"  # Fallback

    # ──────────────────────────────────────────────────────────────
    # Strengths/Weaknesses identification
    # ──────────────────────────────────────────────────────────────

    @staticmethod
    def _identify_strengths(criterion_results: Dict[str, Any]) -> List[str]:
        """Identify student strengths based on criterion evaluation."""
        strengths = []
        for criterion_key, result in criterion_results.items():
            level = result.get("level", 0) if isinstance(result, dict) else 0
            if level >= 3:  # Proficient or above
                criterion_names = {
                    "c1_knowledge_application": "Knowledge Application",
                    "c2_problem_identification": "Problem Identification",
                    "c3_design_evaluation": "Design Evaluation",
                    "c4_tools_techniques_limitations": "Tools & Techniques",
                    "c5_prompt_craft_verifiability": "Prompt Craft & Verifiability",
                }
                strengths.append(f"{criterion_names[criterion_key]} (Level {level})")
        return strengths

    @staticmethod
    def _identify_weaknesses(criterion_results: Dict[str, Any], technical_errors: list) -> List[str]:
        """Identify student weaknesses based on criterion evaluation."""
        weaknesses = []
        for criterion_key, result in criterion_results.items():
            level = result.get("level", 0) if isinstance(result, dict) else 0
            if level <= 1:  # Beginning or Not addressed
                criterion_names = {
                    "c1_knowledge_application": "Knowledge Application",
                    "c2_problem_identification": "Problem Identification",
                    "c3_design_evaluation": "Design Evaluation",
                    "c4_tools_techniques_limitations": "Tools & Techniques",
                    "c5_prompt_craft_verifiability": "Prompt Craft & Verifiability",
                }
                weaknesses.append(f"{criterion_names[criterion_key]} (Level {level})")
        
        # Add technical errors as weaknesses
        for error in set(technical_errors):
            weaknesses.append(f"Technical concern: {error}")
        
        return weaknesses if weaknesses else ["No major weaknesses identified - good baseline"]

    # ──────────────────────────────────────────────────────────────
    # Recommendations generation
    # ──────────────────────────────────────────────────────────────

    @staticmethod
    def _generate_recommendations(criterion_results: dict, technical_errors: list, improvements: list) -> List[str]:
        """Generate actionable improvement recommendations."""
        recommendations = []
        
        # Add recommendations based on criterion levels
        for criterion_key, result in criterion_results.items():
            level = result.get("level", 0) if isinstance(result, dict) else 0
            suggestion = PromptEvaluationService._get_improvement_suggestion_pattern(criterion_key, level)
            recommendations.append(suggestion)
        
        # Add technical error-based recommendations
        for error in list(technical_errors)[:3]:  # Top 3 errors
            recommendations.append(f"Address: {error}")
        
        # Add general improvement recommendations
        if not any("verifiable" in r.lower() for r in recommendations):
            recommendations.append("Ensure all claims are supported with evidence or examples")
        if not any("specific" in r.lower() for r in recommendations):
            recommendations.append("Provide concrete examples or case studies to support your statements")
        
        return recommendations[:6]  # Max 6 recommendations

    @staticmethod
    def _get_improvement_suggestion_pattern(criterion_key: str, level: int) -> str:
        """Generate a pattern-based improvement suggestion."""
        patterns = {
            ("c1_knowledge_application", 1): "Explicitly state which knowledge from your studies you are applying",
            ("c1_knowledge_application", 2): "Provide one concrete example of application",
            ("c1_knowledge_application", 3): "Describe the application context and outcomes",
            ("c2_problem_identification", 1): "State the problem with specific symptoms and impact",
            ("c2_problem_identification", 2): "Include the problem scope and stakeholders affected",
            ("c3_design_evaluation", 1): "Propose at least one design alternative",
            ("c3_design_evaluation", 2): "Compare your design against at least one alternative",
            ("c4_tools_techniques_limitations", 1): "Name the specific tools or frameworks you intend to use",
            ("c4_tools_techniques_limitations", 2): "Discuss at least one limitation or constraint",
            ("c5_prompt_craft_verifiability", 1): "Add measurable criteria or examples to support your claims",
            ("c5_prompt_craft_verifiability", 2): "Include at least one concrete example or case study",
        }
        return patterns.get((criterion_key, str(level)), "Review and expand on this criterion")

    # ──────────────────────────────────────────────────────────────
    # Minimal evaluation for empty/short prompts
    # ──────────────────────────────────────────────────────────────

    @staticmethod
    def _minimal_evaluation(prompt_text: str) -> Dict[str, Any]:
        """Provide a minimal evaluation when prompt is too short or empty."""
        return {
            "criterion_results": {
                k: {"level": 0, "indicators_present": [], "indicators_missing": ["Prompt too short for evaluation"]}
                for k in CRITERIA_WEIGHTS.keys()
            },
            "total_score": 0.0,
            "band": "Not yet competent",
            "evidence": {k: [] for k in CRITERIA_WEIGHTS.keys()},
            "technical_errors": ["Prompt too short for meaningful evaluation - minimum 50 characters recommended"],
            "improvements": ["Write a more detailed prompt (minimum 50 characters)"],
            "strengths": [],
            "weaknesses": ["Prompt insufficient for evaluation"],
            "recommendations": ["Write at least 50 characters describing your prompt idea"],
        }
