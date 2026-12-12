import json
import logging
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import PromptScenario, PromptSubmission
from .evaluation_service import PromptEvaluationService

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────
# Part B Prompt Evaluation Endpoint
# ──────────────────────────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def prompt_evaluate(request):
    """Evaluate a student's Part B prompt against C1–C5 rubric."""
    try:
        data = json.loads(request.body)
        prompt_text = data.get("prompt_text", "").strip()
        submission_id = data.get("submission_id")

        if not prompt_text:
            return Response({
                "success": False,
                "error": "Prompt text is required"
            }, status=400)

        # If submission_id provided, verify ownership and update status
        submission = None
        if submission_id:
            submission = get_object_or_404(PromptSubmission, id=submission_id)
            if submission.student_id != request.user.id:
                return Response({
                    "success": False,
                    "error": "Not authorized for this submission"
                }, status=403)
            submission.prompt_text = prompt_text
            submission.status = "evaluated"
            submission.evaluation_completed_at = datetime.now()
        else:
            submission = None

        # Perform the evaluation
        evaluation_result = PromptEvaluationService.evaluate_prompt(prompt_text)

        # Prepare the response data
        response_data = {
            "success": True,
            "total_score": evaluation_result["total_score"],
            "band": evaluation_result["band"],
            "criterion_results": {},
            "evidence": {},
            "strengths": evaluation_result["strengths"],
            "weaknesses": evaluation_result["weaknesses"],
            "recommendations": evaluation_result["recommendations"],
            "technical_errors": evaluation_result["technical_errors"],
        }

        # Add detailed criterion results
        criterion_names = {
            "c1_knowledge_application": "Knowledge Application",
            "c2_problem_identification": "Problem Identification", 
            "c3_design_evaluation": "Design Evaluation",
            "c4_tools_techniques_limitations": "Tools & Techniques",
            "c5_prompt_craft_verifiability": "Prompt Craft & Verifiability",
        }

        for criterion_key, result in evaluation_result["criterion_results"].items():
            response_data["criterion_results"][criterion_key] = {
                "criterion_name": criterion_names.get(criterion_key, criterion_key),
                "level": result.get("level", 0),
                "indicators_present": result.get("indicators_present", []),
                "indicators_missing": result.get("indicators_missing", []),
                "evidence_quotes": result.get("evidence_quotes", []),
                "technical_errors": result.get("technical_errors", []),
                "improvement_suggestions": result.get("improvement_suggestions", []),
            }

            # Add evidence for this criterion
            if criterion_key in evaluation_result["evidence"]:
                response_data["evidence"][criterion_key] = {
                    "quotes": evaluation_result["evidence"][criterion_key],
                }

        # Save evaluation to submission if submission_id provided
        if submission:
            submission.ip_evaluation = evaluation_result
            submission.ip_score = evaluation_result["total_score"]
            submission.status = "evaluated"
            submission.evaluation_completed_at = datetime.now()
            submission.save()

        return Response(response_data)

    except json.JSONDecodeError:
        return Response({
            "success": False,
            "error": "Invalid JSON payload"
        }, status=400)
    except Exception as e:
        logger.error(f"Prompt evaluation error: {e}")
        return Response({
            "success": False,
            "error": "Internal server error during prompt evaluation"
        }, status=500)


# ──────────────────────────────────────────────────────────────────
# Part B Prompt Submission Endpoint
# ──────────────────────────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def prompt_submit(request):
    """Submit a Part B prompt for evaluation."""
    try:
        data = json.loads(request.body)
        scenario_id = data.get("scenario_id")
        prompt_text = data.get("prompt_text", "").strip()
        word_count = data.get("word_count", 0)

        if not prompt_text:
            return Response({
                "success": False,
                "error": "Prompt text is required"
            }, status=400)

        if word_count < 300 or word_count > 600:
            return Response({
                "success": False,
                "error": f"Prompt must be between 300-600 words (got {word_count})"
            }, status=400)

        # Get the scenario
        scenario = get_object_or_404(PromptScenario, id=scenario_id)

        # Check if student already has an incomplete submission
        existing = PromptSubmission.objects.filter(
            student=request.user,
            scenario=scenario,
            status="in_progress"
        ).first()

        if existing:
            return Response({
                "already_submitted": True,
                "submission_id": existing.id,
                "message": "You already have an in-progress Part B submission."
            })

        # Create the submission
        submission = PromptSubmission.objects.create(
            student=request.user,
            scenario=scenario,
            prompt_text=prompt_text,
            word_count=word_count,
            status="submitted",
        )

        # Try to evaluate immediately
        try:
            evaluation_result = PromptEvaluationService.evaluate_prompt(prompt_text)

            submission.ip_evaluation = evaluation_result
            submission.ip_score = evaluation_result["total_score"]
            submission.status = "evaluated"
            submission.evaluation_completed_at = datetime.now()
            submission.save()

        except Exception as e:
            # Evaluation may fail for short prompts; mark as submitted for manual review
            logger.warning(f"Auto-evaluation failed: {e}")
            submission.status = "submitted"
            submission.save()

        return Response({
            "success": True,
            "submission_id": submission.id,
            "scenario": submission.scenario.scenario_name,
            "word_count": submission.word_count,
            "message": "Prompt submitted successfully" if submission.status == "evaluated" else "Prompt submitted pending evaluation",
        })

    except json.JSONDecodeError:
        return Response({
            "success": False,
            "error": "Invalid JSON payload"
        }, status=400)
    except Exception as e:
        logger.error(f"Prompt submission error: {e}")
        return Response({
            "success": False,
            "error": "Internal server error during prompt submission"
        }, status=500)