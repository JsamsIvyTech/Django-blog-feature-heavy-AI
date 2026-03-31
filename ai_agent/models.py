from django.db import models
from django.contrib.auth.models import User

class AIConversation(models.Model):
    """AI conversation history tied to drafts or posts"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_conversations')
    draft = models.ForeignKey('blog.Draft', on_delete=models.CASCADE, related_name='ai_conversations', null=True, blank=True)
    title = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Conversation {self.id} - {self.user.username}"


class AIMessage(models.Model):
    """Individual messages in AI conversation"""
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'AI Assistant'),
    ]
    
    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.role}: {self.content[:50]}"
