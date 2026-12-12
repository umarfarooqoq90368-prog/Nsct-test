import json
import logging
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db import transaction

from .models import ChatSession, ChatMessage
from .embedding_services import EmbeddingService
from .vector_db import VectorDatabase

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────
# AI Tutor Query Endpoint
# ──────────────────────────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def tutor_query(request):
    """Handle AI tutor queries with syllabus grounding."""
    try:
        query_data = json.loads(request.body)
        user_query = query_data.get("query", "")
        conversation_history = query_data.get("conversation_history", [])
        syllabus_filters = query_data.get("syllabus_filters", {})
        source_references = query_data.get("source_references", [])
        
        if not user_query:
            return Response({
                "success": False,
                "error": "Query cannot be empty"
            }, status=400)
        
        # Generate embedding for the query
        embedding_service = EmbeddingService()
        query_embedding = embedding_service.get_embedding(user_query)
        
        if query_embedding is None:
            return Response({
                "success": False,
                "error": "Unable to process query - embedding service unavailable"
            }, status=500)
        
        # Perform semantic retrieval with filters
        vector_db = VectorDatabase()
        retrieved_chunks = vector_db.semantic_retrieve(
            user_query,
            program=syllabus_filters.get("program"),
            subject=syllabus_filters.get("subject"),
            topic=syllabus_filters.get("topic"),
            limit=5,
        )
        
        # Build context from retrieved syllabus content
        context_parts = []
        references = []
        
        for chunk in retrieved_chunks:
            text = chunk.get("content_text", "")
            similarity = chunk.get("similarity", 0)
            if text and similarity > 0.3:  # Threshold for relevance
                context_parts.append(text)
                references.append({
                    "title": chunk.get("content_title", "Syllabus Content"),
                    "similarity": round(similarity * 100, 1),
                    "content_type": chunk.get("content_type"),
                })
        
        # Construct the enhanced prompt with syllabus context
        context = "\n\n".join(context_parts) if context_parts else ""
        
        # Format conversation history
        history_text = ""
        if conversation_history:
            for turn in conversation_history[-6:]:  # Last 6 turns
                role = turn.get("role", "user")
                content = turn.get("content", "")
                history_text += f"{role}: {content}\n"
        
        # Generate AI response (placeholder - in production would call LLM)
        # For now, generate a response based on available context
        if context:
            response_text = generate_response_with_context(user_query, context, history_text)
        else:
            response_text = generate_general_response(user_query, history_text)
        
        # Format source references
        formatted_references = []
        for ref in references:
            formatted_references.append({
                "title": ref.get("title", "Syllabus Content"),
                "similarity": ref.get("similarity", 0),
            })
        
        # Save chat session if student is authenticated
        try:
            session, created = ChatSession.objects.get_or_create(
                student=request.user,
                defaults={
                    "title": f"Tutor Chat - {initialProgram or 'NSCT'}",
                    "program": syllabus_filters.get("program", ""),
                    "subject": syllabus_filters.get("subject", ""),
                    "topic": syllabus_filters.get("topic", ""),
                }
            )
            
            # Save the messages
            all_messages = conversation_history + [
                {"role": "user", "content": user_query},
                {"role": "assistant", "content": response_text}
            ]
            
            # Keep only last 20 turns to avoid DB bloat
            all_messages = all_messages[-20:]
            
            # Clear existing messages and save new ones
            ChatMessage.objects.filter(session=session).delete()
            
            for i, msg in enumerate(all_messages):
                ChatMessage.objects.create(
                    session=session,
                    message_type=msg.get("role", "user"),
                    content=msg.get("content", ""),
                    metadata={
                        "similarity": ref.get("similarity", 0),
                        "source_title": ref.get("title", "")
                    } if i < len(references) else {},
                    created_at=datetime.now(),
                )
        except Exception as e:
            logger.error(f"Failed to save chat session: {e}")
        
        return Response({
            "success": True,
            "response": response_text,
            "source_references": formatted_references,
            "retrieved_topics": [r.get("content_title") for r in retrieved_chunks[:3]],
        })
        
    except json.JSONDecodeError:
        return Response({
            "success": False,
            "error": "Invalid JSON payload"
        }, status=400)
    except Exception as e:
        logger.error(f"Tutor query error: {e}")
        return Response({
            "success": False,
            "error": "Internal server error during tutor query"
        }, status=500)


def generate_response_with_context(query, context, history):
    """Generate a response incorporating syllabus context."""
    # This is a placeholder - in production would call LLM with the context
    query_lower = query.lower()
    
    # Simple keyword-based responses for demo
    if any(word in query_lower for word in ["algorithm", "sort", "search"]):
        return f"Based on your syllabus context: Algorithms are fundamental problem-solving methods. Key concepts include algorithm analysis, time complexity (Big O notation), and efficient data structures for implementation."
    
    if any(word in query_lower for word in ["database", "sql", "query"]):
        return f"Based on your syllabus context: Database systems cover data modeling, relational algebra, SQL query optimization, normalization forms, and transaction management concepts."
    
    if any(word in query_lower for word in ["network", "protocol", "tcp", "ip"]):
        return f"Based on your syllabus context: Computer Networks covers protocol layers, TCP/IP suite, routing algorithms, network security, and performance optimization techniques."
    
    if any(word in query_lower for word in ["operating", "system", "process"]):
        return f"Based on your syllabus context: Operating Systems manage hardware resources, process scheduling, memory management, file systems, and security controls at the system level."
    
    # General response when no specific syllabus match
    return f"Based on your NSCT syllabus context: {query}. For detailed explanations, please refer to your course materials or let me know if you'd like me to search for specific topics in your syllabus."


def generate_general_response(query, history):
    """Generate a general AI response without syllabus context."""
    # Placeholder general response
    return f"I'd be happy to help with your question: {query}. As an NSCT AI Tutor, I'm specifically grounded in your degree program syllabus for the most relevant answers. Could you specify which topic or course you're studying?"


# ──────────────────────────────────────────────────────────────────
# AI Tutor Search Endpoint
# ──────────────────────────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def tutor_search(request):
    """Search syllabus content semantically."""
    try:
        search_data = json.loads(request.body)
        query = search_data.get("query", "")
        program = search_data.get("program")
        subject = search_data.get("subject")
        topic = search_data.get("topic")
        limit = search_data.get("limit", 5)
        
        if not query:
            return Response({
                "success": False,
                "error": "Search query cannot be empty"
            }, status=400)
        
        vector_db = VectorDatabase()
        results = vector_db.semantic_retrieve(
            query,
            program=program,
            subject=subject,
            topic=topic,
            limit=limit,
        )
        
        return Response({
            "success": True,
            "results": results,
        })
        
    except json.JSONDecodeError:
        return Response({
            "success": False,
            "error": "Invalid JSON payload"
        }, status=400)
    except Exception as e:
        logger.error(f"Tutor search error: {e}")
        return Response({
            "success": False,
            "error": "Internal server error during syllabus search"
        }, status=500)


# ──────────────────────────────────────────────────────────────────
# Chat Session Endpoints
# ──────────────────────────────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def chat_sessions(request):
    """Get chat sessions for authenticated student."""
    try:
        sessions = ChatSession.objects.filter(student=request.user).order_by("-updated_at")
        sessions_data = []
        
        for session in sessions:
            latest_message = session.messages.order_by("-created_at").first()
            sessions_data.append({
                "id": session.id,
                "title": session.title,
                "program": session.program,
                "subject": session.subject,
                "topic": session.topic,
                "updated_at": session.updated_at.isoformat(),
                "last_message": latest_message.content[:50] if latest_message else "No messages",
                "message_count": session.messages.count(),
            })
        
        return Response({
            "success": True,
            "sessions": sessions_data,
        })
        
    except Exception as e:
        logger.error(f"Chat sessions error: {e}")
        return Response({
            "success": False,
            "error": "Failed to load chat sessions"
        }, status=500)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def chat_session_save(request):
    """Save chat session with messages."""
    try:
        save_data = json.loads(request.body)
        session_id = save_data.get("session_id")
        messages = save_data.get("messages", [])
        
        if session_id:
            # Update existing session
            session = get_object_or_404(ChatSession, id=session_id, student=request.user)
        else:
            # Create new session
            session = ChatSession.objects.create(
                student=request.user,
                title=f"Tutor Chat - {datetime.now().strftime('%Y-%m-%d')}",
            )
        
        # Save messages
        ChatMessage.objects.filter(session=session).delete()
        
        for i, msg_data in enumerate(messages):
            msg_type = msg_data.get("message_type", "user")
            # Ensure we have a valid message type
            if msg_type not in dict(ChatMessage.CHAT_MESSAGE_TYPE_CHOICES).keys():
                msg_type = "user"
            
            ChatMessage.objects.create(
                session=session,
                message_type=msg_type,
                content=msg_data.get("content", ""),
                metadata=msg_data.get("metadata", {}),
                created_at=datetime.now(),
            )
        
        session.updated_at = datetime.now()
        session.save()
        
        return Response({
            "success": True,
            "session_id": session.id,
            "message_count": len(messages),
        })
        
    except Exception as e:
        logger.error(f"Chat session save error: {e}")
        return Response({
            "success": False,
            "error": "Failed to save chat session"
        }, status=500)