from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import re
from collections import Counter

class SEOAnalyzerView(APIView):
    """SEO analysis for blog content"""
    
    def post(self, request):
        """Analyze content for SEO optimization"""
        try:
            title = request.data.get('title', '').strip()
            content = request.data.get('content', '').strip()
            keywords = request.data.get('keywords', '').strip()
            
            if not content:
                return Response(
                    {'error': 'Content is required'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Perform SEO analysis
            analysis = self.analyze_seo(title, content, keywords)
            
            return Response({
                'success': True,
                'analysis': analysis
            })
            
        except Exception as e:
            return Response(
                {'error': f'Failed to analyze SEO: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def analyze_seo(self, title, content, keywords):
        """Comprehensive SEO analysis"""
        analysis = {
            'score': 0,
            'max_score': 100,
            'checks': [],
            'recommendations': [],
            'keyword_density': {},
            'readability': self.analyze_readability(content),
            'meta_suggestions': {}
        }
        
        # Title analysis
        if title:
            title_score = 0
            if len(title) >= 50 and len(title) <= 60:
                analysis['checks'].append({
                    'category': 'Title',
                    'status': 'pass',
                    'message': 'Title length is optimal (50-60 characters)'
                })
                title_score += 15
            elif len(title) < 50:
                analysis['checks'].append({
                    'category': 'Title',
                    'status': 'warning',
                    'message': 'Title is too short (aim for 50-60 characters)'
                })
                analysis['recommendations'].append('Make your title more descriptive to reach 50-60 characters')
                title_score += 5
            else:
                analysis['checks'].append({
                    'category': 'Title',
                    'status': 'error',
                    'message': 'Title is too long (over 60 characters)'
                })
                analysis['recommendations'].append('Shorten your title to under 60 characters for better SEO')
                title_score += 5
            
            # Check if title contains keywords
            if keywords:
                keyword_list = [k.strip().lower() for k in keywords.split(',')]
                title_lower = title.lower()
                keyword_in_title = any(kw in title_lower for kw in keyword_list)
                
                if keyword_in_title:
                    analysis['checks'].append({
                        'category': 'Title',
                        'status': 'pass',
                        'message': 'Title contains target keywords'
                    })
                    title_score += 10
                else:
                    analysis['checks'].append({
                        'category': 'Title',
                        'status': 'warning',
                        'message': 'Title does not contain target keywords'
                    })
                    analysis['recommendations'].append('Include your main keywords in the title')
            
            analysis['score'] += title_score
        else:
            analysis['checks'].append({
                'category': 'Title',
                'status': 'error',
                'message': 'No title provided'
            })
            analysis['recommendations'].append('Add a compelling title to your content')
        
        # Content length analysis
        word_count = len(content.split())
        if word_count >= 300:
            analysis['checks'].append({
                'category': 'Content',
                'status': 'pass',
                'message': f'Content has sufficient length ({word_count} words)'
            })
            analysis['score'] += 15
        else:
            analysis['checks'].append({
                'category': 'Content',
                'status': 'warning',
                'message': f'Content is too short ({word_count} words, aim for 300+)'
            })
            analysis['recommendations'].append('Expand your content to at least 300 words for better SEO')
            analysis['score'] += 5
        
        # Keyword density analysis
        if keywords:
            keyword_list = [k.strip().lower() for k in keywords.split(',')]
            content_lower = content.lower()
            content_words = content_lower.split()
            total_words = len(content_words)
            
            for keyword in keyword_list:
                if keyword:
                    keyword_count = content_lower.count(keyword)
                    density = (keyword_count / total_words) * 100 if total_words > 0 else 0
                    analysis['keyword_density'][keyword] = round(density, 2)
                    
                    if 1 <= density <= 2:
                        analysis['checks'].append({
                            'category': 'Keywords',
                            'status': 'pass',
                            'message': f'Good density for "{keyword}" ({density:.1f}%)'
                        })
                        analysis['score'] += 5
                    elif density < 1:
                        analysis['checks'].append({
                            'category': 'Keywords',
                            'status': 'warning',
                            'message': f'Low density for "{keyword}" ({density:.1f}%)'
                        })
                        analysis['recommendations'].append(f'Increase usage of "{keyword}" to 1-2% density')
                    else:
                        analysis['checks'].append({
                            'category': 'Keywords',
                            'status': 'error',
                            'message': f'High density for "{keyword}" ({density:.1f}%) - may be keyword stuffing'
                        })
                        analysis['recommendations'].append(f'Reduce usage of "{keyword}" to avoid keyword stuffing')
        
        # Heading structure analysis
        headings = re.findall(r'<h([1-6])[^>]*>(.*?)</h[1-6]>', content, re.IGNORECASE)
        if headings:
            h1_count = sum(1 for level, text in headings if level == '1')
            if h1_count == 1:
                analysis['checks'].append({
                    'category': 'Structure',
                    'status': 'pass',
                    'message': 'Content has exactly one H1 tag'
                })
                analysis['score'] += 10
            elif h1_count == 0:
                analysis['checks'].append({
                    'category': 'Structure',
                    'status': 'error',
                    'message': 'Content has no H1 tag'
                })
                analysis['recommendations'].append('Add one H1 tag for your main heading')
            else:
                analysis['checks'].append({
                    'category': 'Structure',
                    'status': 'error',
                    'message': f'Content has {h1_count} H1 tags (should have exactly one)'
                })
                analysis['recommendations'].append('Use only one H1 tag per page')
            
            # Check heading hierarchy
            has_h2 = any(level == '2' for level, text in headings)
            if has_h2:
                analysis['checks'].append({
                    'category': 'Structure',
                    'status': 'pass',
                    'message': 'Content uses H2 tags for subheadings'
                })
                analysis['score'] += 5
            else:
                analysis['checks'].append({
                    'category': 'Structure',
                    'status': 'warning',
                    'message': 'No H2 tags found for subheadings'
                })
                analysis['recommendations'].append('Use H2 tags to break up content into sections')
        else:
            analysis['checks'].append({
                'category': 'Structure',
                'status': 'warning',
                'message': 'No heading tags found'
            })
            analysis['recommendations'].append('Use heading tags (H1, H2, etc.) to structure your content')
        
        # Meta description suggestion
        if title and content:
            # Generate meta description
            sentences = re.split(r'[.!?]+', content)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
            meta_desc = ' '.join(sentences[:2])[:160]
            
            analysis['meta_suggestions'] = {
                'meta_description': meta_desc,
                'meta_title': title[:60] if len(title) > 60 else title
            }
            
            analysis['checks'].append({
                'category': 'Meta',
                'status': 'pass',
                'message': 'Meta description generated'
            })
            analysis['score'] += 5
        
        # Internal links check (basic)
        internal_links = re.findall(r'href=[\'"]?([^\'" >]+)', content)
        if any('localhost' in link or 'your-site' in link for link in internal_links):
            analysis['checks'].append({
                'category': 'Links',
                'status': 'pass',
                'message': 'Content contains internal links'
            })
            analysis['score'] += 5
        else:
            analysis['checks'].append({
                'category': 'Links',
                'status': 'warning',
                'message': 'No internal links found'
            })
            analysis['recommendations'].append('Add internal links to other relevant content on your site')
        
        # Calculate final score
        analysis['score'] = min(analysis['score'], 100)
        
        # Add overall assessment
        if analysis['score'] >= 80:
            analysis['overall'] = 'Excellent SEO optimization'
        elif analysis['score'] >= 60:
            analysis['overall'] = 'Good SEO optimization'
        elif analysis['score'] >= 40:
            analysis['overall'] = 'Fair SEO optimization'
        else:
            analysis['overall'] = 'Poor SEO optimization'
        
        return analysis
    
    def analyze_readability(self, content):
        """Basic readability analysis"""
        words = content.split()
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return {'score': 0, 'level': 'Very Difficult'}
        
        avg_sentence_length = len(words) / len(sentences)
        
        # Simple readability score based on sentence length
        if avg_sentence_length <= 15:
            score = 90
            level = 'Easy'
        elif avg_sentence_length <= 20:
            score = 70
            level = 'Fairly Easy'
        elif avg_sentence_length <= 25:
            score = 50
            level = 'Standard'
        else:
            score = 30
            level = 'Difficult'
        
        return {
            'score': score,
            'level': level,
            'avg_sentence_length': round(avg_sentence_length, 1),
            'total_words': len(words),
            'total_sentences': len(sentences)
        }
