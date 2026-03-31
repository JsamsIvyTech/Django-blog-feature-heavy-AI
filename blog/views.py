from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from django.utils.text import slugify
from django.views.generic import TemplateView

from blog.models import Post, Comment, Draft
from blog.serializers import PostSerializer, PostListSerializer, CommentSerializer, DraftSerializer


# Django Views (Template-based)
class PostListView(ListView):
    """Display list of published blog posts"""
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'
    paginate_by = 10
    
    def get_queryset(self):
        return Post.objects.filter(published=True).select_related('author')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Blog'
        return context


class PostDetailView(DetailView):
    """Display single blog post with comments"""
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
    
    def get_queryset(self):
        return Post.objects.filter(published=True)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['approved_comments'] = self.object.comments.filter(approved=True)
        return context

    def post(self, request, *args, **kwargs):
        """Handle comment submission"""
        self.object = self.get_object()
        context = self.get_context_data(object=self.object)

        if request.method == 'POST':
            from blog.models import Comment
            name = request.POST.get('name')
            email = request.POST.get('email')
            content = request.POST.get('comment')

            if name and email and content:
                Comment.objects.create(
                    post=self.object,
                    author=name,
                    email=email,
                    content=content,
                    approved=True  # Auto-approve for now
                )
                # Add success message
                from django.contrib import messages
                messages.success(request, 'Your comment has been posted successfully!')
            else:
                # Add error message
                from django.contrib import messages
                messages.error(request, 'Please fill in all fields.')

        return self.render_to_response(context)


class PostCreateView(LoginRequiredMixin, CreateView):
    """Create a new blog post"""
    model = Post
    template_name = 'blog/post_form.html'
    fields = ['title', 'content', 'excerpt', 'featured_image', 'published']
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.slug = slugify(form.instance.title)
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('blog:post_detail', kwargs={'slug': self.object.slug})


class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Update a blog post"""
    model = Post
    template_name = 'blog/post_form.html'
    fields = ['title', 'content', 'excerpt', 'featured_image', 'published']
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
    
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author
    
    def form_valid(self, form):
        form.instance.slug = slugify(form.instance.title)
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('blog:post_detail', kwargs={'slug': self.object.slug})


class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Delete a blog post"""
    model = Post
    template_name = 'blog/post_confirm_delete.html'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
    success_url = reverse_lazy('blog:post_list')
    
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author


class DraftListView(LoginRequiredMixin, ListView):
    """Display user's draft posts"""
    model = Draft
    template_name = 'blog/draft_list.html'
    context_object_name = 'drafts'
    paginate_by = 10
    
    def get_queryset(self):
        return Draft.objects.filter(author=self.request.user)


class DraftCreateView(LoginRequiredMixin, CreateView):
    """Create a new draft"""
    model = Draft
    template_name = 'blog/draft_form.html'
    fields = ['title', 'content']

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('blog:draft_detail', kwargs={'pk': self.object.pk})


class DraftDetailView(LoginRequiredMixin, DetailView):
    """Display and edit a draft with AI assistance"""
    model = Draft
    template_name = 'blog/draft_detail.html'
    context_object_name = 'draft'
    
    def get_queryset(self):
        return Draft.objects.filter(author=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get or create AI conversation for this draft
        try:
            from ai_agent.models import AIConversation
            if self.request.user.is_authenticated:
                conversation, created = AIConversation.objects.get_or_create(
                    user=self.request.user,
                    draft=self.object,
                    defaults={'title': f'AI Assistant for "{self.object.title or "Untitled Draft"}"'}
                )
                context['ai_conversation'] = conversation
                print(f"SUCCESS: User: {self.request.user}, Draft: {self.object.id}, Conversation ID: {conversation.id}, Created: {created}")
            else:
                context['ai_conversation'] = None
                print("User not authenticated")
        except Exception as e:
            print(f"ERROR creating conversation: {e}")
            # Try to create without draft relation as fallback
            try:
                from ai_agent.models import AIConversation
                conversation = AIConversation.objects.create(
                    user=self.request.user,
                    title=f'AI Assistant for "{self.object.title or "Untitled Draft"}"'
                )
                context['ai_conversation'] = conversation
                print(f"FALLBACK: Created conversation ID: {conversation.id}")
            except Exception as e2:
                print(f"FALLBACK ERROR: {e2}")
                context['ai_conversation'] = None
        return context


class SearchView(ListView):
    """Search functionality for blog posts"""
    model = Post
    template_name = 'blog/search_results.html'
    context_object_name = 'posts'
    paginate_by = 10
    
    def get_queryset(self):
        query = self.request.GET.get('q', '').strip()
        if query:
            return Post.objects.filter(
                Q(title__icontains=query) | 
                Q(content__icontains=query) |
                Q(excerpt__icontains=query)
            ).filter(published=True).select_related('author')
        return Post.objects.none()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get('q', '').strip()
        context['query'] = query
        context['title'] = f'Search Results for "{query}"' if query else 'Search'
        return context


class TagDetailView(ListView):
    """Display posts by tag"""
    model = Post
    template_name = 'blog/tag_detail.html'
    context_object_name = 'posts'
    paginate_by = 10
    
    def get_queryset(self):
        tag_slug = self.kwargs['slug']
        return Post.objects.filter(
            tags__slug=tag_slug,
            published=True
        ).select_related('author').distinct()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tag_slug = self.kwargs['slug']
        try:
            from blog.models import Tag
            tag = Tag.objects.get(slug=tag_slug)
            context['tag'] = tag
            context['title'] = f'Posts tagged with "{tag.name}"'
        except Tag.DoesNotExist:
            context['tag'] = None
            context['title'] = 'Tag Not Found'
        return context


class AnalyticsView(LoginRequiredMixin, TemplateView):
    """Analytics dashboard for blog statistics"""
    template_name = 'blog/analytics.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get statistics
        from blog.models import Post, Comment, Draft, Tag
        from django.db.models import Count, Q
        
        # Basic counts
        total_posts = Post.objects.filter(published=True).count()
        total_views = Post.objects.filter(published=True).aggregate(
            total=Count('view_count')
        )['total'] or 0
        total_comments = Comment.objects.filter(approved=True).count()
        total_drafts = Draft.objects.filter(author=self.request.user).count()
        
        # Popular posts (by views)
        popular_posts = Post.objects.filter(published=True).order_by('-view_count')[:5]
        
        # Recent activity
        recent_posts = Post.objects.filter(published=True).order_by('-created_at')[:3]
        recent_comments = Comment.objects.filter(approved=True).order_by('-created_at')[:3]
        recent_drafts = Draft.objects.filter(author=self.request.user).order_by('-updated_at')[:3]
        
        # Combine recent activity
        recent_activity = []
        for post in recent_posts:
            recent_activity.append({
                'type': 'post',
                'title': post.title,
                'description': f'Published new post',
                'timestamp': post.created_at
            })
        for comment in recent_comments:
            recent_activity.append({
                'type': 'comment',
                'title': f'Comment on {comment.post.title}',
                'description': f'By {comment.author}',
                'timestamp': comment.created_at
            })
        for draft in recent_drafts:
            recent_activity.append({
                'type': 'draft',
                'title': draft.title or f'Draft {draft.id}',
                'description': 'Updated draft',
                'timestamp': draft.updated_at
            })
        
        # Sort by timestamp
        recent_activity.sort(key=lambda x: x['timestamp'], reverse=True)
        recent_activity = recent_activity[:5]
        
        # Tag analytics
        tag_analytics = Tag.objects.annotate(
            post_count=Count('posts')
        ).filter(post_count__gt=0).order_by('-post_count')[:9]
        
        context.update({
            'total_posts': total_posts,
            'total_views': total_views,
            'total_comments': total_comments,
            'total_drafts': total_drafts,
            'popular_posts': popular_posts,
            'recent_activity': recent_activity,
            'tag_analytics': tag_analytics,
            'title': 'Analytics Dashboard'
        })
        
        return context


# REST Framework ViewSets (API endpoints)
class PostViewSet(viewsets.ModelViewSet):
    """
    API endpoints for posts
    GET /api/posts/ - List all published posts
    POST /api/posts/ - Create new post (authenticated)
    GET /api/posts/{id}/ - Get post detail
    PUT /api/posts/{id}/ - Update post (owner only)
    DELETE /api/posts/{id}/ - Delete post (owner only)
    GET /api/posts/{id}/comments/ - Get post comments
    POST /api/posts/{id}/comments/ - Add comment
    """
    queryset = Post.objects.filter(published=True)
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    parser_classes = (MultiPartParser, FormParser)
    lookup_field = 'slug'
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PostListSerializer
        return PostSerializer
    
    def get_queryset(self):
        queryset = Post.objects.all()
        
        # Filter by search query
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | 
                Q(content__icontains=search)
            )
        
        # Filter by author
        author = self.request.query_params.get('author', None)
        if author:
            queryset = queryset.filter(author__username=author)
        
        # Filter by published status (for authenticated users only)
        if not self.request.user.is_authenticated:
            queryset = queryset.filter(published=True)
        elif not self.request.user.is_staff:
            queryset = queryset.filter(
                Q(published=True) | Q(author=self.request.user)
            )
        
        return queryset.select_related('author')
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
    
    def perform_update(self, serializer):
        if serializer.instance.author != self.request.user:
            raise PermissionError("You can only edit your own posts")
        serializer.save()
    
    @action(detail=True, methods=['get', 'post'], url_path='comments')
    def comments(self, request, slug=None):
        """Get or post comments for a post"""
        post = self.get_object()
        
        if request.method == 'GET':
            comments = post.comments.filter(approved=True)
            serializer = CommentSerializer(comments, many=True)
            return Response(serializer.data)
        
        elif request.method == 'POST':
            serializer = CommentSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save(post=post)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DraftViewSet(viewsets.ModelViewSet):
    """
    API endpoints for drafts
    GET /api/drafts/ - List user's drafts
    POST /api/drafts/ - Create new draft
    GET /api/drafts/{id}/ - Get draft detail
    PUT /api/drafts/{id}/ - Update draft
    DELETE /api/drafts/{id}/ - Delete draft
    """
    serializer_class = DraftSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Draft.objects.filter(author=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
