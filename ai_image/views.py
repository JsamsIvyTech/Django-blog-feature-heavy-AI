from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import hashlib

class AIGenerateImageView(APIView):
    """Generate AI images for blog content"""
    
    def post(self, request):
        """Generate image from prompt"""
        try:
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
            # For demo, we'll use Lorem Picsum with seed based on prompt
            seed = hashlib.md5(prompt.encode()).hexdigest()[:8]
            image_url = f"https://picsum.photos/seed/{seed}/512/512.jpg"
            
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
