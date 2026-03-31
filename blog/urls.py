"""
URL configuration for blog app
"""
from django.urls import path
from blog import views
from blog.template_views import TemplateListView, preview_template, initialize_templates
from blog.calendar_views import ContentCalendarView
from blog.health_views import health_check, metrics

app_name = 'blog'

urlpatterns = [
    # Blog post views
    path('', views.PostListView.as_view(), name='post_list'),
    path('post/create/', views.PostCreateView.as_view(), name='post_create'),
    path('post/<slug:slug>/edit/', views.PostUpdateView.as_view(), name='post_edit'),
    path('post/<slug:slug>/delete/', views.PostDeleteView.as_view(), name='post_delete'),
    path('post/<slug:slug>/', views.PostDetailView.as_view(), name='post_detail'),
    path('search/', views.SearchView.as_view(), name='search'),
    path('tag/<slug:slug>/', views.TagDetailView.as_view(), name='tag_detail'),
    path('analytics/', views.AnalyticsView.as_view(), name='analytics'),
    path('templates/', TemplateListView.as_view(), name='templates'),
    path('calendar/', ContentCalendarView.as_view(), name='calendar'),

    # Draft views
    path('drafts/', views.DraftListView.as_view(), name='draft_list'),
    path('drafts/create/', views.DraftCreateView.as_view(), name='draft_create'),
    path('drafts/<int:pk>/', views.DraftDetailView.as_view(), name='draft_detail'),
    
    # Health and monitoring
    path('health/', health_check, name='health_check'),
    path('metrics/', metrics, name='metrics'),
    
    # Template API endpoints
    path('api/templates/<int:template_id>/preview/', preview_template, name='preview_template'),
    path('api/templates/initialize/', initialize_templates, name='initialize_templates'),
]
