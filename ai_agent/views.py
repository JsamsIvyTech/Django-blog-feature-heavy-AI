from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from ai_agent.models import AIConversation, AIMessage
from ai_agent.serializers import AIConversationSerializer, AIMessageSerializer
from ai_agent.agent import get_agent
from blog.models import Draft


class AIConversationViewSet(viewsets.ModelViewSet):
    """
    API endpoints for AI conversations
    GET /api/ai/conversations/ - List user's conversations
    POST /api/ai/conversations/ - Create new conversation
    GET /api/ai/conversations/{id}/ - Get conversation detail
    POST /api/ai/conversations/{id}/messages/ - Send message to AI
    POST /api/ai/conversations/{id}/suggest_improvements/ - Get writing suggestions
    POST /api/ai/conversations/{id}/generate_outline/ - Generate blog outline
    POST /api/ai/conversations/{id}/improve_text/ - Improve text
    POST /api/ai/conversations/{id}/seo_suggestions/ - Get SEO suggestions
    """
    serializer_class = AIConversationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return AIConversation.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        draft_id = self.request.data.get('draft')
        draft = None
        if draft_id:
            draft = get_object_or_404(Draft, id=draft_id, author=self.request.user)
        serializer.save(user=self.request.user, draft=draft)
    
    @action(detail=True, methods=['post'], url_path='chat')
    def chat(self, request, pk=None):
        """Send a message and get AI response"""
        conversation = self.get_object()
        message_content = request.data.get('message', '').strip()
        
        if not message_content:
            return Response(
                {'error': 'Message content is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Save user message
        user_message = AIMessage.objects.create(
            conversation=conversation,
            role='user',
            content=message_content
        )
        
        # Get AI response
        agent = get_agent()
        
        # Build message history for context
        messages = []
        for msg in conversation.messages.all():
            messages.append({
                'role': msg.role,
                'content': msg.content
            })
        
        response_data = agent.chat(messages)
        
        if response_data['success']:
            # Save AI response
            ai_message = AIMessage.objects.create(
                conversation=conversation,
                role='assistant',
                content=response_data['message']
            )
            return Response({
                'user_message': AIMessageSerializer(user_message).data,
                'assistant_message': AIMessageSerializer(ai_message).data
            }, status=status.HTTP_201_CREATED)
        else:
            # Delete the user message if AI failed
            user_message.delete()
            return Response(
                {'error': response_data.get('error', 'Failed to get AI response')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'], url_path='suggest-improvements')
    def suggest_improvements(self, request, pk=None):
        """Get writing improvement suggestions"""
        print(f"Suggest improvements called for conversation {pk}")
        conversation = self.get_object()
        content = request.data.get('content', '').strip()
        
        if not content:
            return Response(
                {'error': 'Content is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        agent = get_agent()
        result = agent.get_writing_suggestions(content)
        
        if result['success']:
            # Save the suggestion in conversation
            user_msg = AIMessage.objects.create(
                conversation=conversation,
                role='user',
                content=f"Please suggest improvements for this content:\n\n{content[:500]}..."
            )
            ai_msg = AIMessage.objects.create(
                conversation=conversation,
                role='assistant',
                content=result['suggestions']
            )
            
            return Response({
                'suggestions': result['suggestions'],
                'message_id': ai_msg.id
            })
        else:
            return Response(
                {'error': result.get('error', 'Failed to get suggestions')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'], url_path='generate-outline')
    def generate_outline(self, request, pk=None):
        """Generate a blog post outline"""
        conversation = self.get_object()
        topic = request.data.get('topic', '').strip()
        style = request.data.get('style', 'informative')
        
        if not topic:
            return Response(
                {'error': 'Topic is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        agent = get_agent()
        result = agent.generate_outline(topic, style)
        
        if result['success']:
            # Save in conversation
            user_msg = AIMessage.objects.create(
                conversation=conversation,
                role='user',
                content=f"Generate an outline for a {style} blog post about: {topic}"
            )
            ai_msg = AIMessage.objects.create(
                conversation=conversation,
                role='assistant',
                content=result['outline']
            )
            
            return Response({
                'outline': result['outline'],
                'message_id': ai_msg.id
            })
        else:
            return Response(
                {'error': result.get('error', 'Failed to generate outline')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'], url_path='generate-image')
    def generate_image(self, request, pk=None):
        """Generate AI image for content"""
        try:
            import requests
            from PIL import Image
            import io
            import base64
            from django.core.files.base import ContentFile
            
            # Get prompt from request
            prompt = request.data.get('prompt', '').strip()
            style = request.data.get('style', 'realistic')
            size = request.data.get('size', '512x512')
            
            if not prompt:
                return Response(
                    {'error': 'Prompt is required'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Generate image using a free API (placeholder for demo)
            # In production, you'd use DALL-E, Midjourney, or Stable Diffusion
            image_url = f"https://picsum.photos/seed/{hash(prompt)}/512/512.jpg"
            
            return Response({
                'success': True,
                'image_url': image_url,
                'prompt': prompt,
                'style': style,
                'size': size
            })
            
        except Exception as e:
            return Response(
                {'error': f'Failed to generate image: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        """Improve text based on improvement type"""
        conversation = self.get_object()
        text = request.data.get('text', '').strip()
        improvement_type = request.data.get('type', 'clarity')
        
        if not text:
            return Response(
                {'error': 'Text is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        agent = get_agent()
        result = agent.improve_text(text, improvement_type)
        
        if result['success']:
            # Save in conversation
            user_msg = AIMessage.objects.create(
                conversation=conversation,
                role='user',
                content=f"Improve this text for {improvement_type}:\n\n{text[:500]}..."
            )
            ai_msg = AIMessage.objects.create(
                conversation=conversation,
                role='assistant',
                content=result['improved_text']
            )
            
            return Response({
                'improved_text': result['improved_text'],
                'message_id': ai_msg.id
            })
        else:
            return Response(
                {'error': result.get('error', 'Failed to improve text')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'], url_path='seo-suggestions')
    def seo_suggestions(self, request, pk=None):
        """Get SEO suggestions for blog post"""
        conversation = self.get_object()
        title = request.data.get('title', '').strip()
        content = request.data.get('content', '').strip()
        
        if not title or not content:
            return Response(
                {'error': 'Title and content are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        agent = get_agent()
        result = agent.generate_seo_suggestions(title, content)
        
        if result['success']:
            # Save in conversation
            user_msg = AIMessage.objects.create(
                conversation=conversation,
                role='user',
                content=f"Provide SEO suggestions for this post:\nTitle: {title}"
            )
            ai_msg = AIMessage.objects.create(
                conversation=conversation,
                role='assistant',
                content=result['seo_suggestions']
            )
            
            return Response({
                'seo_suggestions': result['seo_suggestions'],
                'message_id': ai_msg.id
            })
        else:
            return Response(
                {'error': result.get('error', 'Failed to get SEO suggestions')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
