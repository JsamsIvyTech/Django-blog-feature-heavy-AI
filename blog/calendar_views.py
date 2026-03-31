from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.http import JsonResponse
from django.db.models import Count, Q
from django.core.paginator import Paginator
from datetime import datetime, timedelta
from calendar import month_name
from blog.models import Post, Draft
import json


class ContentCalendarView(LoginRequiredMixin, TemplateView):
    """Content calendar for planning blog posts"""
    template_name = 'blog/calendar.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get current month and year
        now = datetime.now()
        month = int(self.request.GET.get('month', now.month))
        year = int(self.request.GET.get('year', now.year))
        
        context['current_month'] = month
        context['current_year'] = year
        context['month_name'] = month_name[month]
        context['title'] = f'Content Calendar - {month_name[month]} {year}'
        
        # Get pagination parameters
        page = self.request.GET.get('page', 1)
        items_per_page = 10  # Limit items per page for better performance
        
        # Get paginated calendar data
        context['calendar_data'] = self.get_calendar_data(month, year, page, items_per_page)
        
        return context
    
    def get_calendar_data(self, month, year, page=1, items_per_page=5):  # Reduced from 10 to 5
        """Get calendar data for the specified month with aggressive pagination"""
        # Get posts for the month (limited and optimized)
        posts_query = Post.objects.filter(
            published=True,
            created_at__year=year,
            created_at__month=month
        ).select_related('author').prefetch_related('tags').order_by('-created_at')
        
        # Get drafts for the month (limited and optimized)
        drafts_query = Draft.objects.filter(
            author=self.request.user,
            created_at__year=year,
            created_at__month=month
        ).prefetch_related('tags').order_by('-created_at')
        
        # Get total counts for stats (without loading all objects)
        total_posts = posts_query.count()
        total_drafts = drafts_query.count()
        
        # Paginate posts (very small page size)
        posts_paginator = Paginator(posts_query, items_per_page)
        posts_page = posts_paginator.get_page(page)
        
        # Paginate drafts (very small page size)
        drafts_paginator = Paginator(drafts_query, items_per_page)
        drafts_page = drafts_paginator.get_page(page)
        
        # Build calendar data with very limited items
        calendar_data = {
            'posts': self.format_posts(posts_page.object_list),
            'drafts': self.format_drafts(drafts_page.object_list),
            'stats': self.get_stats(month, year, total_posts, total_drafts),
            'pagination': {
                'posts': {
                    'current_page': posts_page.number,
                    'total_pages': posts_paginator.num_pages,
                    'has_next': posts_page.has_next(),
                    'has_previous': posts_page.has_previous(),
                },
                'drafts': {
                    'current_page': drafts_page.number,
                    'total_pages': drafts_paginator.num_pages,
                    'has_next': drafts_page.has_next(),
                    'has_previous': drafts_page.has_previous(),
                }
            }
        }
        
        return calendar_data
    
    def format_posts(self, posts):
        """Format posts data efficiently"""
        formatted_posts = []
        for post in posts:
            formatted_posts.append({
                'id': post.id,
                'title': post.title,
                'date': post.created_at.strftime('%Y-%m-%d'),
                'author': post.author.username,
                'slug': post.slug,
                'views': post.view_count,
                'tags': [{'name': tag.name, 'color': tag.color} for tag in post.tags.all()[:3]]  # Limit tags
            })
        return formatted_posts
    
    def format_drafts(self, drafts):
        """Format drafts data efficiently"""
        formatted_drafts = []
        for draft in drafts:
            formatted_drafts.append({
                'id': draft.id,
                'title': draft.title or f'Draft {draft.id}',
                'date': draft.created_at.strftime('%Y-%m-%d'),
                'word_count': len(draft.content.split()),
                'updated_at': draft.updated_at.strftime('%Y-%m-%d'),
                'tags': [{'name': tag.name, 'color': tag.color} for tag in draft.tags.all()[:3]]  # Limit tags
            })
        return formatted_drafts
    
    def get_stats(self, month, year, total_posts=None, total_drafts=None):
        """Get statistics efficiently"""
        # Use provided counts or calculate them
        if total_posts is None:
            posts_stats = Post.objects.filter(
                published=True,
                created_at__year=year,
                created_at__month=month
            ).aggregate(
                total=Count('id'),
                total_views=Count('view_count')
            )
            total_posts = posts_stats['total'] or 0
            total_views = posts_stats['total_views'] or 0
        else:
            # Only get views count if total_posts was provided
            views_stats = Post.objects.filter(
                published=True,
                created_at__year=year,
                created_at__month=month
            ).aggregate(total_views=Count('view_count'))
            total_views = views_stats['total_views'] or 0
        
        if total_drafts is None:
            drafts_stats = Draft.objects.filter(
                author=self.request.user,
                created_at__year=year,
                created_at__month=month
            ).aggregate(total=Count('id'))
            total_drafts = drafts_stats['total'] or 0
        
        # Get weekday distribution efficiently (limited to current month only)
        weekday_data = Post.objects.filter(
            published=True,
            created_at__year=year,
            created_at__month=month
        ).extra({'weekday': "strftime('%%w', created_at)"}).values('weekday').annotate(count=Count('id')).order_by('weekday')
        
        weekday_counts = [0] * 7
        max_count = 0
        for data in weekday_data:
            weekday_counts[int(data['weekday'])] = data['count']
            max_count = max(max_count, data['count'])
        
        # Limit the maximum value to prevent chart from growing too tall
        max_display_value = min(max_count, 10)  # Cap at 10 for visual clarity
        
        # Get draft progress efficiently
        drafts = Draft.objects.filter(
            author=self.request.user,
            created_at__year=year,
            created_at__month=month
        )
        
        draft_total = drafts.count()
        completed = drafts.filter(content__regex=r'\b\w+\b.*\b\w+\b.*\b\w+\b').count()  # Rough estimate for completed drafts
        in_progress = drafts.filter(content__regex=r'\b\w+\b.*\b\w+\b').exclude(content__regex=r'\b\w+\b.*\b\w+\b.*\b\w+\b').count()
        
        return {
            'total_posts': total_posts,
            'total_drafts': total_drafts,
            'total_views': total_views,
            'posts_by_weekday': {
                'labels': ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'],
                'data': weekday_counts,
                'max_value': max_display_value
            },
            'draft_progress': {
                'total': draft_total,
                'completed': completed,
                'in_progress': in_progress,
                'not_started': draft_total - completed - in_progress
            }
        }


def calendar_api_data(request):
    """API endpoint for calendar data"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    
    try:
        month = int(request.GET.get('month', datetime.now().month))
        year = int(request.GET.get('year', datetime.now().year))
        
        view = ContentCalendarView()
        view.request = request
        calendar_data = view.get_calendar_data(month, year)
        
        return JsonResponse({
            'success': True,
            'data': calendar_data
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


def content_planning_suggestions(request):
    """Get AI-powered content planning suggestions"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    
    try:
        # Get user's recent content
        recent_posts = Post.objects.filter(
            author=request.user,
            published=True
        ).order_by('-created_at')[:10]
        
        recent_drafts = Draft.objects.filter(
            author=request.user
        ).order_by('-updated_at')[:5]
        
        # Generate suggestions based on patterns
        suggestions = []
        
        # Analyze posting frequency
        if recent_posts.count() < 2:
            suggestions.append({
                'type': 'frequency',
                'title': 'Increase Posting Frequency',
                'description': 'Try to post at least once per week to maintain audience engagement.',
                'priority': 'high'
            })
        
        # Analyze content types
        post_titles = [post.title.lower() for post in recent_posts]
        if 'tutorial' in ' '.join(post_titles):
            suggestions.append({
                'type': 'variety',
                'title': 'Add Content Variety',
                'description': 'You have many tutorials. Consider adding reviews or opinion pieces.',
                'priority': 'medium'
            })
        
        # Check drafts progress
        if recent_drafts.count() > 3:
            suggestions.append({
                'type': 'completion',
                'title': 'Complete Your Drafts',
                'description': f'You have {recent_drafts.count()} drafts waiting to be published.',
                'priority': 'high'
            })
        
        # Seasonal suggestions
        current_month = datetime.now().month
        if current_month in [12, 1, 2]:
            suggestions.append({
                'type': 'seasonal',
                'title': 'Holiday Content',
                'description': 'Consider creating content around New Year resolutions and winter topics.',
                'priority': 'low'
            })
        
        return JsonResponse({
            'success': True,
            'suggestions': suggestions
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
