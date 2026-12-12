from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

@dataclass
class IndicatorResult:
    criterion: str
    level: int  # 0-4
    indicators_present: List[str] = field(default_factory=list)
    indicators_missing: List[str] = field(default_factory=list)
    evidence_quotes: List[str] = field(default_factory=list)
    technical_errors: List[str] = field(default_factory=list)
    improvement_suggestions: List[str] = field(default_factory=list)

@dataclass
class PromptEvaluation:
    c1_knowledge_application: IndicatorResult = field(default_factory=IndicatorResult)
    c2_problem_identification: IndicatorResult = field(default_factory=IndicatorResult)
    c3_design_evaluation: IndicatorResult = field(default_factory=IndicatorResult)
    c4_tools_techniques_limitations: IndicatorResult = field(default_factory=IndicatorResult)
    c5_prompt_craft_verifiability: IndicatorResult = field(default_factory=IndicatorResult)
    
    total_score: float = 0.0
    band: str = "Not yet competent"  # Distinguished, Proficient, Competent, Not yet competent
    
    def compute_scores(self):
        """Compute scores using the rubric: Criterion Marks = Criterion Weight  times  Level / 4"""
        weights = {
            "c1_knowledge_application": 20,
            "c2_problem_identification": 25,
            "c3_design_evaluation": 25,
            "c4_tools_techniques_limitations": 20,
            "c5_prompt_craft_verifiability": 10,
        }
        
        total = 0
        for key, weight in weights.items():
            result = getattr(self, key)
            # Criterion Marks = Criterion Weight  times  Level / 4
            level = result.level
            criterion_marks = weight * level / 4
            total += criterion_marks
        
        self.total_score = round(total, 2)
        
        # Determine result band
        if self.total_score >= 80:
            self.band = "Distinguished"
        elif self.total_score >= 65:
            self.band = "Proficient"
        elif self.total_score >= 50:
            self.band = "Competent"
        else:
            self.band = "Not yet competent"
