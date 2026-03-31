from django.db import models
from django.contrib.auth.models import User


class BlogPostTemplate(models.Model):
    """Pre-defined blog post templates"""
    name = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=[
        ('tutorial', 'Tutorial'),
        ('review', 'Review'),
        ('listicle', 'Listicle'),
        ('howto', 'How-To Guide'),
        ('opinion', 'Opinion Piece'),
        ('news', 'News Article'),
        ('story', 'Story'),
        ('interview', 'Interview'),
    ])
    structure = models.JSONField(help_text="Template structure with sections")
    created_at = models.DateTimeField(auto_now_add=True)
    is_premium = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['category', 'name']
        verbose_name = 'Blog Post Template'
        verbose_name_plural = 'Blog Post Templates'
    
    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


class UserTemplateUsage(models.Model):
    """Track which templates users have used"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    template = models.ForeignKey(BlogPostTemplate, on_delete=models.CASCADE)
    used_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-used_at']
        unique_together = ['user', 'template']
    
    def __str__(self):
        return f"{self.user.username} used {self.template.name}"
