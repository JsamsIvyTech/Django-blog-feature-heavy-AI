"""
DRF Serializers for Blog and AI Agent models
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from blog.models import Post, Comment, Draft
from ai_agent.models import AIConversation, AIMessage


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['id', 'author', 'email', 'content', 'created_at', 'approved']
        read_only_fields = ['created_at']


class PostSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    comment_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = ['id', 'author', 'title', 'slug', 'content', 'excerpt', 
                  'created_at', 'updated_at', 'published', 'featured_image',
                  'comments', 'comment_count']
        read_only_fields = ['created_at', 'updated_at']
    
    def get_comment_count(self, obj):
        return obj.comments.filter(approved=True).count()


class PostListSerializer(serializers.ModelSerializer):
    """Simplified serializer for post lists"""
    author_name = serializers.CharField(source='author.username', read_only=True)
    comment_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = ['id', 'title', 'slug', 'excerpt', 'author_name', 
                  'created_at', 'featured_image', 'comment_count']
    
    def get_comment_count(self, obj):
        return obj.comments.filter(approved=True).count()


class DraftSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    
    class Meta:
        model = Draft
        fields = ['id', 'author', 'title', 'content', 'created_at', 
                  'updated_at', 'ai_suggestions']
        read_only_fields = ['created_at', 'updated_at']


class AIMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIMessage
        fields = ['id', 'role', 'content', 'created_at']
        read_only_fields = ['created_at']


class AIConversationSerializer(serializers.ModelSerializer):
    messages = AIMessageSerializer(many=True, read_only=True)
    
    class Meta:
        model = AIConversation
        fields = ['id', 'user', 'draft', 'title', 'created_at', 'updated_at', 'messages']
        read_only_fields = ['user', 'created_at', 'updated_at']

