from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .models import Question, QuestionOption
from .serializers import QuestionSerializer, QuestionOptionSerializer
from .ai_services import QuestionGenerationService, AIConfiguration
from subjects.models import Subject


class QuestionViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def list_by_subject(self, request):
        subject_id = request.query_params.get("subject_id")
        topic_id = request.query_params.get("topic_id")
        difficulty = request.query_params.get("difficulty")
        cognitive_level = request.query_params.get("cognitive_level")
        limit = int(request.query_params.get("limit", 10))
        
        queryset = Question.objects.filter(is_approved=True)
        if subject_id:
            queryset = queryset.filter(subject_id=subject_id)
        if topic_id:
            queryset = queryset.filter(topic_id=topic_id)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        if cognitive_level:
            queryset = queryset.filter(cognitive_level=cognitive_level)
        queryset = queryset[:limit]
        serializer = QuestionSerializer(queryset, many=True)
        return Response({
            "success": True,
            "count": queryset.count(),
            "questions": serializer.data
        })

    @action(methods=["get"], detail=False)
    def practice_history(self, request):
        limit = int(request.query_params.get("limit", 10))
        queryset = Question.objects.filter(is_approved=True)[:limit]
        serializer = QuestionSerializer(queryset, many=True)
        return Response({
            "success": True,
            "questions": serializer.data
        })

    @action(methods=["post"], detail=False)
    def generate(self, request):
        """AI-powered question generation with syllabus grounding."""
        subject_id = request.data.get("subject_id")
        topic_id = request.data.get("topic_id")
        difficulty = request.data.get("difficulty", "medium")
        num_questions = request.data.get("num_questions", 1)
        cognitive_level = request.data.get("cognitive_level", "apply")
        program = request.data.get("program", "bs_cs")
        
        if not subject_id:
            return Response({
                "success": False,
                "error": "subject_id is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            service = QuestionGenerationService()
            result = service.generate_mcq(
                program=program,
                subject_id=int(subject_id),
                topic_id=int(topic_id) if topic_id else None,
                difficulty=difficulty,
                cognitive_level=cognitive_level,
                num_questions=num_questions,
            )
            
            if result.get("success"):
                return Response({
                    "success": True,
                    "message": result.get("message", "Questions generated successfully"),
                    "questions_created": result.get("questions_created", 0),
                    "questions_skipped": result.get("questions_skipped", 0),
                    "status": "pending_approval",  # Requires admin review
                })
            else:
                return Response({
                    "success": False,
                    "error": result.get("error", "Generation failed"),
                    "fallback_suggestion": "Check AI API credentials and try again",
                }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
                
        except ValueError as e:
            return Response({
                "success": False,
                "error": str(e),
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger = __import__('logging').getLogger(__name__)
            logger.error(f"Question generation error: {e}")
            return Response({
                "success": False,
                "error": "Internal server error during question generation",
                "fallback_suggestion": "Check configuration and retry",
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(methods=["get"], detail=False)
    def admin_config(self, request):
        """Return AI configuration status for admin dashboard."""
        config = AIConfiguration.get_env_variables()
        capabilities = AIConfiguration.get_generation_capabilities()
        provider_status = AIConfiguration.test_provider_connection("openai")
        
        return Response({
            "environment_variables": config,
            "generation_capabilities": capabilities,
            "provider_test": provider_status,
        })

    @action(methods=["post"], detail=False)
    def bulk_approve(self, request):
        """Admin: Bulk approve questions by IDs."""
        question_ids = request.data.get("question_ids", [])
        
        if not question_ids:
            return Response({
                "success": False,
                "error": "question_ids list is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from .models import Question
            updated = Question.objects.filter(
                id__in=question_ids, 
                status="pending_approval"
            ).update(status="approved")
            
            return Response({
                "success": True,
                "questions_approved": updated,
                "message": f"Approved {updated} questions"
            })
        except Exception as e:
            return Response({
                "success": False,
                "error": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)