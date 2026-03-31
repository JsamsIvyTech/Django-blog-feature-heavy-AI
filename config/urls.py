"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from django.contrib.auth.views import LogoutView
from ai_image import views as ai_image_views
from seo import views as seo_views

# Initialize the API router
router = DefaultRouter()

# Register viewsets lazily to avoid circular imports
def get_router():
    from blog.views import PostViewSet, DraftViewSet
    from ai_agent.views import AIConversationViewSet
    from blog.comment_views import CommentViewSet
    
    router.register(r'posts', PostViewSet, basename='post')
    router.register(r'drafts', DraftViewSet, basename='draft')
    router.register(r'ai/conversations', AIConversationViewSet, basename='ai_conversation')
    router.register(r'comments', CommentViewSet, basename='comment')
    return router

# Get the configured router
api_router = get_router()

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('blog.urls')),
    path('api/', include(api_router.urls)),
    path('api-auth/', include('rest_framework.urls')),
    path('logout/', LogoutView.as_view(), name='logout'),  # Add logout URL
    path('api/seo/', seo_views.SEOAnalyzerView.as_view(), name='seo_analyzer'), # Add SEO analyzer
    path('api/image/', ai_image_views.AIGenerateImageView.as_view(), name='ai_generate_image'), # Add AI image generation
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
