from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.db import connection
from django.core.cache import cache
from django.conf import settings
import time
from datetime import datetime

@require_GET
def health_check(request):
    """
    Health check endpoint for monitoring
    Returns JSON with system status
    """
    try:
        # Check database connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    # Check cache
    try:
        cache.set('health_check', 'ok', 10)
        cache_result = cache.get('health_check')
        cache_status = "healthy" if cache_result == 'ok' else "unhealthy"
    except Exception as e:
        cache_status = f"unhealthy: {str(e)}"
    
    # Check AI functionality
    try:
        from ai_agent.agent import get_agent
        agent = get_agent()
        ai_status = "healthy"
    except Exception as e:
        ai_status = f"unhealthy: {str(e)}"
    
    # Get system info
    system_info = {
        "status": "healthy" if all(status == "healthy" for status in [db_status, cache_status, ai_status]) else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "environment": settings.DEBUG and "development" or "production",
        "checks": {
            "database": db_status,
            "cache": cache_status,
            "ai_agent": ai_status,
        },
        "uptime": time.time() - getattr(health_check, '_start_time', time.time()),
    }
    
    # Store start time for uptime calculation
    if not hasattr(health_check, '_start_time'):
        health_check._start_time = time.time()
    
    return JsonResponse(system_info)

@require_GET
def metrics(request):
    """
    Metrics endpoint for monitoring
    Returns performance metrics
    """
    try:
        from blog.models import Post, Comment, Tag, Draft
        
        # Get counts
        metrics = {
            "posts": {
                "total": Post.objects.count(),
                "published": Post.objects.filter(published=True).count(),
                "drafts": Draft.objects.count(),
            },
            "comments": {
                "total": Comment.objects.count(),
                "approved": Comment.objects.filter(approved=True).count(),
                "pending": Comment.objects.filter(approved=False).count(),
            },
            "tags": Tag.objects.count(),
            "users": {
                "total": len(set(Post.objects.values_list('author_id', flat=True))),
            },
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        return JsonResponse(metrics)
        
    except Exception as e:
        return JsonResponse({
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat(),
        }, status=500)
