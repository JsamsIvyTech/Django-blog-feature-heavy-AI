from django import template
from django.db import models
from blog.models import Tag

register = template.Library()


@register.simple_tag
def get_all_tags():
    """Get all tags with post counts"""
    return Tag.objects.all().order_by('name')


@register.simple_tag
def get_popular_tags():
    """Get popular tags (tags with most posts)"""
    return Tag.objects.annotate(
        post_count=models.Count('posts')
    ).filter(post_count__gt=0).order_by('-post_count')[:10]


@register.filter
def tag_color_class(tag):
    """Generate CSS class for tag color"""
    return f"tag-{tag.slug}"


@register.inclusion_tag('blog/tags_display.html')
def show_tags(post):
    """Display tags for a post"""
    tags = post.tags.all()
    return {'tags': tags}
