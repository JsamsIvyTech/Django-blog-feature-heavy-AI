from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from blog.template_models import BlogPostTemplate, UserTemplateUsage
from blog.templates_data import DEFAULT_TEMPLATES


class TemplateListView(LoginRequiredMixin, ListView):
    """Display available blog post templates"""
    model = BlogPostTemplate
    template_name = 'blog/templates.html'
    context_object_name = 'templates'
    
    def get_queryset(self):
        return BlogPostTemplate.objects.all()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Blog Post Templates'
        return context


@login_required
def load_template(request, template_id):
    """Load a template structure for use in draft creation"""
    try:
        template = BlogPostTemplate.objects.get(id=template_id)
        
        # Track usage
        UserTemplateUsage.objects.get_or_create(
            user=request.user,
            template=template
        )
        
        return JsonResponse({
            'success': True,
            'template': {
                'id': template.id,
                'name': template.name,
                'structure': template.structure
            }
        })
    except BlogPostTemplate.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Template not found'
        })


@login_required
def preview_template(request, template_id):
    """Preview a template structure"""
    try:
        template = BlogPostTemplate.objects.get(id=template_id)
        
        return JsonResponse({
            'success': True,
            'template': {
                'id': template.id,
                'name': template.name,
                'description': template.description,
                'category': template.get_category_display(),
                'structure': template.structure
            }
        })
    except BlogPostTemplate.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Template not found'
        })


@login_required
def initialize_templates(request):
    """Initialize default templates"""
    if request.method == 'POST':
        try:
            initialize_default_templates()
            return JsonResponse({
                'success': True,
                'message': 'Templates initialized successfully'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    return JsonResponse({
        'success': False,
        'error': 'POST method required'
    })


@login_required
def generate_from_template(request, template_id):
    """Generate content from a template using AI"""
    try:
        template = BlogPostTemplate.objects.get(id=template_id)
        
        # This would integrate with the AI agent to generate content
        # For now, return the template structure
        return JsonResponse({
            'success': True,
            'content': f"Generated content based on {template.name} template",
            'structure': template.structure
        })
    except BlogPostTemplate.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Template not found'
        })


def initialize_default_templates():
    """Create default templates if they don't exist"""
    from blog.templates_data import DEFAULT_TEMPLATES
    
    for template_data in DEFAULT_TEMPLATES:
        BlogPostTemplate.objects.get_or_create(
            name=template_data['name'],
            defaults={
                'description': template_data['description'],
                'category': template_data['category'],
                'structure': template_data['structure'],
                'is_premium': False
            }
        )
