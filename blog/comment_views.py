from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from blog.models import Comment
from blog.serializers import CommentSerializer


class CommentViewSet(viewsets.ModelViewSet):
    """
    API endpoints for comments
    GET /api/comments/ - List comments for a post
    POST /api/comments/ - Create new comment
    GET /api/comments/{id}/ - Get comment detail
    PUT /api/comments/{id}/ - Update comment
    DELETE /api/comments/{id}/ - Delete comment
    """
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        post_id = self.request.query_params.get('post', None)
        if post_id:
            return Comment.objects.filter(post_id=post_id, approved=True).select_related('post')
        return Comment.objects.filter(approved=True).select_related('post')
    
    def perform_create(self, serializer):
        # Comments are created with approved=False by default
        serializer.save(approved=False)
