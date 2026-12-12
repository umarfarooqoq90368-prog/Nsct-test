import json
import logging
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q, Count, Avg

from exams.models import Examination
from questions.models import Question
from users.models import User
from .models import StudentResult, TopicPerformance, SubjectPerformance, PerformanceRecommendation

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────
# Student Result Endpoints
# ────────────────────────────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_results(request):
    """Get all results for authenticated student."""
    try:
        results = StudentResult.objects.filter(student=request.user).order_by("-created_at")
        results_data = []

        for result in results:
            # Get related exam details
            exam = result.examination
            results_data.append({
                "id": result.id,
                "examination_id": exam.id if exam else None,
                "part": exam.part if exam else "unknown",
                "exam_type": exam.exam_type if exam else "unknown",
                "status": exam.status if exam else "unknown",
                "score": result.part_a_score + result.part_b_score if exam else 0,
                "part_a_score": result.part_a_score,
                "part_b_score": result.part_b_score,
                "total_questions": exam.attempted_questions if exam else 0,
                "correct_count": exam.correct_answers if exam else 0,
                "percentage": result.percentage,
                "grade": result.grade,
                "performance_category": result.performance_category,
                "completed_at": exam.start_time.isoformat() if exam and exam.start_time else None,
                "date": result.completed_at.isoformat() if result.completed_at else None,
            })

        return Response({
            "success": True,
            "results": results_data,
            "count": len(results_data),
        })

    except Exception as e:
        logger.error(f"Student results error: {e}")
        return Response({
            "success": False,
            "error": "Failed to load student results"
        }, status=500)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_result_detail(request, result_id):
    """Get details for a specific result."""
    try:
        result = get_object_or_404(StudentResult, id=result_id, student=request.user)

        # Get topic and subject performance
        topic_perfs = result.topic_performances.all()[:10]  # Top 10
        subject_perfs = result.subject_performances.all()[:10]

        recommendations = result.recommendations.all()[:5]

        data = {
            "id": result.id,
            "student": result.student.get_full_name(),
            "examination": result.examination.id if result.examination else None,
            "part_a_score": result.part_a_score,
            "part_b_score": result.part_b_score,
            "total_score": result.total_score,
            "max_possible_score": result.max_possible_score,
            "percentage": result.percentage,
            "grade": result.grade,
            "performance_category": result.performance_category,
            "completed_at": result.completed_at.isoformat() if result.completed_at else None,
            "time_taken_seconds": result.time_taken_seconds,

            "topic_performance": [
                {
                    "topic": tp.topic,
                    "subject": tp.subject,
                    "accuracy": tp.accuracy,
                    "correct_count": tp.correct_count,
                    "attempted_count": tp.attempted_count,
                    "cognitive_level": tp.cognitive_level,
                    "difficulty": tp.difficulty,
                }
                for tp in topic_perfs
            ],

            "subject_performance": [
                {
                    "subject": sp.subject,
                    "program": sp.program,
                    "accuracy": sp.accuracy,
                    "total_questions": sp.total_questions,
                    "correct_count": sp.correct_count,
                    "section_weight": sp.section_weight,
                    "cognitive_level_distribution": sp.cognitive_level_distribution,
                }
                for sp in subject_perfs
            ],

            "recommendations": [
                {
                    "title": r.title,
                    "description": r.description,
                    "recommendation_type": r.recommendation_type,
                    "is_actioned": r.is_actioned,
                }
                for r in recommendations
            ],
        }

        return Response({
            "success": True,
            "result": data,
        })

    except Exception as e:
        logger.error(f"Student result detail error: {e}")
        return Response({
            "success": False,
            "error": "Failed to load result detail"
        }, status=500)


# ──────────────────────────────────────────────────────────────────
# University-Level Aggregate Analytics
# ──────────────────────────────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def university_analytics(request):
    """Get university-level aggregate analytics (admin only)."""
    # Check if user is super_admin or university_admin
    if request.user.role not in ["super_admin", "university_admin"]:
        return Response({
            "success": False,
            "error": "Access denied - administrator required"
        }, status=403)

    try:
        # Get all students in the system
        students = User.objects.filter(role="student")

        # Get all examination results
        all_results = StudentResult.objects.select_related("student", "examination")

        # Calculate aggregates
        total_students = students.count()
        total_exams = all_results.count()

        if total_exams == 0:
            return Response({
                "success": True,
                "aggregates": {
                    "total_students": total_students,
                    "total_examinations": 0,
                    "average_percentage": 0,
                    "grade_distribution": {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0},
                    "subject_performances": [],
                    "cognitive_distribution": {"remember": 0, "understand": 0, "apply": 0, "analyze": 0, "evaluate": 0},
                },
                "top_performers": [],
                "weak_topics": [],
            })

        # Calculate average percentage
        avg_percentage = all_results.aggregate(Avg("percentage"))["percentage__avg"] or 0

        # Grade distribution
        grade_distribution = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
        for result in all_results:
            grade = result.grade
            if grade in grade_distribution:
                grade_distribution[grade] += 1

        # Subject performances (aggregated)
        subject_aggregates = {}
        for result in all_results:
            if result.examination and result.examination.subject:
                subj = result.examination.subject.name
                if subj not in subject_aggregates:
                    subject_aggregates[subj] = {"correct": 0, "total": 0, "students": set()}

                subject_aggregates[subj]["total"] += result.attempted_questions or 0
                subject_aggregates[subj]["correct"] += result.correct_answers or 0
                subject_aggregates[subj]["students"].add(result.student_id)

        # Convert to final format
        subject_performances = []
        for subject, data in subject_aggregates.items():
            accuracy = (data["correct"] / data["total"] * 100) if data["total"] > 0 else 0
            subject_performances.append({
                "subject": subject,
                "accuracy": round(accuracy, 2),
                "total_questions": data["total"],
                "student_count": len(data["students"]),
            })

        # Cognitive level distribution
        cognitive_distribution = {"remember": 0, "understand": 0, "apply": 0, "analyze": 0, "evaluate": 0}

        # Top performers (by percentage)
        top_performers = all_results.order_by("-percentage")[:10].values(
            "student__full_name", "student__student_id", "percentage"
        )

        # Weak topics identification (questions frequently answered incorrectly)
        # This is a simplified version - real implementation would analyze question-level data
        weak_topics = []

        return Response({
            "success": True,
            "aggregates": {
                "total_students": total_students,
                "total_examinations": total_exams,
                "average_percentage": round(avg_percentage, 2),
                "grade_distribution": grade_distribution,
                "subject_performances": subject_performances,
                "cognitive_distribution": cognitive_distribution,
            },
            "top_performers": list(top_performers),
            "weak_topics": weak_topics,
        })

    except Exception as e:
        logger.error(f"University analytics error: {e}")
        return Response({
            "success": False,
            "error": "Failed to load university analytics"
        }, status=500)


# ──────────────────────────────────────────────────────────────────
# Performance Recommendation Endpoints
# ──────────────────────────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def generate_recommendations(request):
    """Generate personalized study recommendations based on results."""
    try:
        student_id = request.user.id

        # Get the student's recent results
        results = StudentResult.objects.filter(student_id=student_id).order_by("-created_at")[:5]

        if not results.exists():
            return Response({
                "success": False,
                "error": "No results found - take an examination first",
                "recommendations": [],
            }, status=404)

        recommendations = []

        for result in results:
            # Analyze weaknesses based on topic performance
            topic_perfs = result.topic_performances.all()

            # Find weak topics (accuracy < 60%)
            weak_topics = topic_perfs.filter(accuracy__lt=60)

            for wp in weak_topics:
                rec_title = f"Review {wp.topic} in {wp.subject}"
                rec_description = (
                    f"Your accuracy in {wp.topic} is {wp.accuracy}%. "
                    f"Practice more questions on this topic and review the related syllabus content."
                )

                rec, created = PerformanceRecommendation.objects.get_or_create(
                    student=request.user,
                    title=rec_title,
                    defaults={
                        "description": rec_description,
                        "recommendation_type": "weak_topic",
                    }
                )

                if not rec.is_actioned:
                    recommendations.append({
                        "title": rec.title,
                        "description": rec.description,
                        "recommendation_type": "weak_topic",
                    })

            # Find strong topics for encouragement
            strong_topics = topic_perfs.filter(accuracy__gte=80)
            for sp in strong_topics:
                rec_title = f"Maintain {sp.topic} excellence"
                rec_description = (
                    f"Great work! Your accuracy in {sp.topic} is {sp.accuracy}%. "
                    f"Continue practicing advanced questions on this topic."
                )

                recommendations.append({
                    "title": rec_title,
                    "description": rec_description,
                    "recommendation_type": "strong_topic",
                })

        # If no specific recommendations from results, add general ones
        if not recommendations:
            recommendations = [
                {
                    "title": "Strengthen Weak Areas",
                    "description": "Focus on topics where your accuracy is below 70%. Review syllabus content and practice more questions.",
                    "recommendation_type": "general",
                },
                {
                    "title": "Regular Practice",
                    "description": "Schedule regular practice sessions to maintain skills and improve performance.",
                    "recommendation_type": "general",
                },
            ]

        return Response({
            "success": True,
            "recommendations": recommendations,
        })

    except Exception as e:
        logger.error(f"Generate recommendations error: {e}")
        return Response({
            "success": False,
            "error": "Failed to generate recommendations"
        }, status=500)
