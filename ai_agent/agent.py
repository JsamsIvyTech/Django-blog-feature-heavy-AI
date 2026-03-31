"""
AI Agent for blog writing assistance and support.
Uses Hugging Face transformers for local AI model instead of external APIs.
"""
import os
import re
from typing import Optional, List, Dict
import random

# Try to import torch and transformers, fall back if not available
try:
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    HUGGINGFACE_AVAILABLE = True
    print("Hugging Face transformers available!")
except ImportError as e:
    print(f"Hugging Face transformers not available: {e}. Using rule-based responses.")
    HUGGINGFACE_AVAILABLE = False
    torch = None
    AutoTokenizer = None
    AutoModelForCausalLM = None

class BlogAIAgent:
    """AI Agent for blog writing assistance using Hugging Face transformers"""

    def __init__(self, model_name="gpt2"):
        """Initialize the AI agent with Hugging Face model"""
        self.model_name = model_name
        
        if HUGGINGFACE_AVAILABLE:
            self.device = "cuda" if torch and torch.cuda.is_available() else "cpu"
            print(f"Using device: {self.device}")
            
            try:
                print(f"Loading model: {model_name}")
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.model = AutoModelForCausalLM.from_pretrained(model_name)
                self.model.to(self.device)
                self.model_loaded = True
                print("Model loaded successfully!")
            except Exception as e:
                print(f"Failed to load model: {e}")
                print("Falling back to rule-based responses")
                self.model_loaded = False
        else:
            print("Hugging Face not available. Using rule-based responses.")
            self.model_loaded = False
        
        # Rule-based suggestions database (fallback)
        self.suggestions_db = {
            'clarity': [
                "Consider breaking down complex sentences into simpler ones.",
                "Use active voice instead of passive voice where possible.",
                "Define technical terms or acronyms on first use.",
                "Ensure each paragraph has a clear main idea.",
                "Use transition words to connect ideas smoothly."
            ],
            'engagement': [
                "Start with a compelling hook or question.",
                "Use personal anecdotes to connect with readers.",
                "Ask rhetorical questions to engage readers.",
                "Include relevant examples or case studies.",
                "End with a call-to-action or thought-provoking statement."
            ],
            'conciseness': [
                "Remove redundant words and phrases.",
                "Combine short sentences where appropriate.",
                "Eliminate unnecessary adjectives and adverbs.",
                "Use precise language instead of vague terms.",
                "Cut repetitive ideas or examples."
            ],
            'grammar': [
                "Check subject-verb agreement in all sentences.",
                "Ensure consistent tense throughout the piece.",
                "Use proper punctuation, especially with lists and quotes.",
                "Verify pronoun usage and antecedents.",
                "Check for run-on sentences and fragments."
            ],
            'tone': [
                "Maintain a consistent professional yet approachable tone.",
                "Use inclusive language that resonates with your audience.",
                "Balance formal and conversational elements appropriately.",
                "Ensure the tone matches your brand voice.",
                "Adapt language to your target audience's preferences."
            ]
        }

        self.outline_templates = {
            'informative': [
                "Introduction - Hook and thesis statement",
                "Background Information - Context and definitions",
                "Main Point 1 - Key facts and evidence",
                "Main Point 2 - Supporting details and examples",
                "Main Point 3 - Additional insights or data",
                "Counterarguments - Address potential objections",
                "Conclusion - Summary and implications"
            ],
            'entertaining': [
                "Attention-Grabbing Hook - Story or surprising fact",
                "Setup - Build context and intrigue",
                "Rising Action - Build excitement with examples",
                "Climax - Most engaging point or revelation",
                "Falling Action - Connect back to main theme",
                "Resolution - Memorable conclusion with takeaway"
            ],
            'technical': [
                "Problem Statement - Define the technical challenge",
                "Requirements Analysis - Technical specifications",
                "Solution Overview - High-level approach",
                "Implementation Details - Step-by-step process",
                "Testing and Validation - Verification methods",
                "Performance Metrics - Results and benchmarks",
                "Conclusion - Lessons learned and future work"
            ],
            'narrative': [
                "Setting the Scene - Establish context and characters",
                "Inciting Incident - The event that starts the story",
                "Rising Action - Build tension and develop plot",
                "Climax - The turning point or main conflict",
                "Falling Action - Resolve immediate conflicts",
                "Resolution - Final outcome and reflection"
            ]
        }

    def generate_response(
        self, prompt: str, max_length: int = 100, user_message: Optional[str] = None
    ) -> str:
        """Generate a response using the Hugging Face model"""
        if not self.model_loaded or not HUGGINGFACE_AVAILABLE:
            return self._fallback_response(user_message or prompt)
        
        try:
            # Encode the input
            input_ids = self.tokenizer.encode(prompt, return_tensors="pt").to(self.device)
            
            # Generate response
            with torch.no_grad():
                output = self.model.generate(
                    input_ids,
                    max_length=max_length,
                    num_return_sequences=1,
                    no_repeat_ngram_size=2,
                    do_sample=True,
                    top_k=50,
                    top_p=0.95,
                    temperature=0.7,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode the response
            response = self.tokenizer.decode(output[0], skip_special_tokens=True)
            
            # Remove the original prompt from the response
            if response.startswith(prompt):
                response = response[len(prompt):].strip()
            
            return response if response else "I understand. How can I help you with your writing?"
            
        except Exception as e:
            print(f"Error generating response: {e}")
            return self._fallback_response(user_message or prompt)

    def _keyword_match_response(self, prompt_lower: str) -> Optional[str]:
        """Match user intent to a canned hint. Returns None if no keyword matches."""
        # Handle simple greetings first
        greetings = ['hey', 'hi', 'hello', 'hey there', 'hi there', 'greetings']
        for greeting in greetings:
            if prompt_lower == greeting or prompt_lower.startswith(greeting + ' '):
                return "Hey! Say what you want a post about—for example: “write a blog post about weekend hiking.”"

        responses = {
            'help': "I can help you with:\n\n📝 **Writing**: Create blog posts, articles, or content\n✏️ **Editing**: Improve clarity, grammar, and flow\n📋 **Outlines**: Structure your ideas before writing\n🔍 **SEO**: Optimize for search engines\n💡 **Ideas**: Generate topics and suggestions\n\nJust tell me what you need!",
            'suggestion': "I'll analyze your content and give specific suggestions to improve it. Please share the text you want me to review.",
            'outline': "I'll create a structured outline for your blog post. Tell me your topic and I'll organize it with:\n\n• Catchy introduction\n• Main points with supporting details\n• Strong conclusion\n• SEO recommendations",
            'seo': "I'll help optimize your content for search engines by:\n\n• Finding the best keywords\n• Improving title and headings\n• Adding internal links\n• Suggesting meta descriptions\n\nShare your content and I'll help!",
            'grammar': "I'll check your text for grammar, spelling, and clarity issues. Paste your content and I'll correct any problems.",
            'tone': "I'll adjust your writing tone to match your audience. Tell me if you want it more formal, casual, professional, or friendly.",
            'clarity': "I'll make your writing clearer and easier to understand. Share your text and I'll simplify complex sentences and improve flow.",
            'engagement': "I'll make your content more engaging with better hooks, examples, and calls-to-action. Show me what you've written!",
            'conciseness': "I'll tighten your writing by removing unnecessary words and making it more direct. Paste your content and I'll make it punchier.",
            'how': "I'll show you exactly how to improve your writing. Share your specific text or tell me your topic, and I'll give you step-by-step guidance.",
            'what': "Tell me what you want to write about, and I'll create it for you. Examples:\n\n• 'Blog post about morning routines'\n• 'Article on remote work tips'\n• 'Guide to learning guitar'",
            'tips': "Here are my best writing tips:\n\n1️⃣ Start with a strong hook that grabs attention\n2️⃣ Use clear, simple language\n3️⃣ Break text into short paragraphs\n4️⃣ Include specific examples\n5️⃣ End with a clear call-to-action\n\nNeed help with any of these?",
            'blog': "I'll write a complete blog post for you. Just give me:\n\n• Your topic\n• Target audience\n• Desired tone\n\nI'll create engaging content with proper structure!",
            'write': "Ready to write! Tell me:\n\n• What you want to write about\n• How long it should be\n• Who it's for\n\nI'll create polished content for you.",
            'improve': "I'll make your content better! Share your text and I'll:\n\n✅ Fix grammar and spelling\n✅ Improve clarity and flow\n✅ Strengthen your message\n✅ Add engaging elements\n\nWhat needs improving?",
            'start': "I'll help you start strong! For your opening, I can create:\n\n• A surprising statistic or fact\n• A relatable story\n• A provocative question\n• A bold statement\n\nWhat's your topic?",
            'structure': "I'll organize your content perfectly! A good structure includes:\n\n🎯 **Hook**: Grab attention immediately\n📖 **Context**: Set the scene\n💡 **Main points**: 3-5 key ideas\n🔗 **Transitions**: Smooth connections\n🎯 **Conclusion**: Clear takeaway\n\nShare your content and I'll structure it!",
            'edit': "I'll edit your content to perfection! Paste your text and I'll improve:\n\n• Grammar and spelling\n• Word choice and clarity\n• Flow and transitions\n• Overall impact\n\nWhat would you like edited?",
            'inspiration': "Need inspiration? Try these opening techniques:\n\n🔥 **'What if I told you...?'**\n📊 **'The data shows...'\n🎯 **'Here's what nobody tells you about...'\n🌟 **'Imagine if...'\n\nWhat's your topic?",
            'publish': "Before you publish, let me check:\n\n✅ Strong, clickable title\n✅ Clear introduction\n✅ Proper formatting\n✅ Call-to-action\n✅ SEO optimization\n\nShare your content and I'll review it!",
            'content': "I'll create amazing content for you! Tell me:\n\n• Topic/subject\n• Content type (blog, article, guide)\n• Target audience\n• Key points to include\n\nI'll deliver polished, engaging content!",
            'article': "I'll write a professional article for you. I need:\n\n• Your topic\n• Article length\n• Target audience\n• Key message\n\nI'll create well-researched, engaging content!",
            'post': "I'll create a great blog post! Just tell me:\n\n• Your topic\n• Post length (short/medium/long)\n• Audience\n• Goal (inform/entertain/persuade)\n\nLet's create something amazing!",
            'fix': "I'll fix whatever's wrong with your writing! Tell me the issue:\n\n❌ Grammar problems\n❌ Unclear sentences\n❌ Boring content\n❌ Wrong tone\n❌ Structure issues\n\nOr just paste the text and I'll identify and fix everything!",
        }

        # Very short or numeric-only prompts: nudge toward a concrete topic
        stripped = prompt_lower.strip()
        if len(stripped) <= 3 and stripped.isdigit():
            return (
                "Got it—you’re starting from a number or short note. "
                "What should this post be about in plain words? "
                "For example: “first day at a new job” or “why I switched to Linux.” "
                "I can suggest a title, outline, or opening paragraph."
            )
        if len(stripped) <= 2:
            return (
                "I can help you draft or plan a blog post. "
                "Tell me your topic in a short phrase, or paste a paragraph you want rewritten."
            )

        # Whole-word (or phrase) style matching — avoid 'write' matching inside 'writing'
        def has_word(w: str) -> bool:
            return bool(re.search(rf'(?<!\w){re.escape(w)}(?!\w)', prompt_lower))

        for keyword, response in responses.items():
            if ' ' in keyword:
                if keyword in prompt_lower:
                    return response
            elif has_word(keyword) or (len(keyword) > 4 and keyword in prompt_lower):
                return response

        return None

    def _fallback_response(self, prompt: str) -> str:
        """Fallback rule-based response when model fails"""
        prompt_lower = prompt.lower().strip()
        hint = self._keyword_match_response(prompt_lower)
        if hint is not None:
            return hint
        return (
            "I’m here to help you write or refine a blog post. "
            "Try one of these: name a topic (“post about habits for beginners”), "
            "ask for an outline, say “help me start” with your subject, "
            "or paste a draft paragraph to tighten or clarify."
        )

    def _wants_written_draft(self, text: str) -> bool:
        lower = text.lower()
        if re.search(
            r'(?i)\b(write|draft|compose)\b.*\b(post|article|blog|piece|essay)\b', text
        ):
            return True
        if re.search(r'(?i)\b(write|draft)\s+(me\s+)?(a\s+)?(blog\s+)?post\b', text):
            return True
        if 'write about' in lower or 'draft about' in lower:
            return True
        if re.search(r'(?i)\bcreate\b.*\b(post|article)\b', text):
            return True
        return False

    def _extract_topic_for_draft(self, text: str) -> Optional[str]:
        """Pull a topic string from a user message, or None."""
        t = text.strip()
        if len(t) < 4:
            return None
        m = re.search(r'(?i)["\'](.+?)["\']', t)
        if m and len(m.group(1).strip()) > 3:
            return m.group(1).strip()
        m = re.search(
            r'(?i)(write|draft|compose)\s+(me\s+)?(a\s+)?(blog\s+)?(post|article)\s+about\s+(.+)$',
            t,
        )
        if m:
            return m.group(6).strip().rstrip('.,!?')
        m = re.search(r'(?i)(write|draft)\s+about\s+(.+)$', t)
        if m:
            return m.group(2).strip().rstrip('.,!?')
        m = re.search(r'(?i)\babout\s+(.+)$', t)
        if m:
            return m.group(1).strip().rstrip('.,!?')
        m = re.search(r'(?i)\bpost\s+on\s+(.+)$', t)
        if m:
            return m.group(1).strip().rstrip('.,!?')
        cleaned = re.sub(
            r'(?i)^(please|can you|will you|could you|i want to|i need to|i\'d like to)\s*[,:]?\s*',
            '',
            t,
        )
        cleaned = re.sub(
            r'(?i)^(write|draft|compose|create)(\s+me)?\s+(a|an|the)?\s*(blog\s+)?(post|article|piece)?\s*(on|for)?\s*',
            '',
            cleaned,
        ).strip()
        if len(cleaned) >= 12:
            return cleaned
        return None

    def _generate_blog_draft(self, topic: str) -> str:
        """Produce real paragraphs the user can edit (no API key required)."""
        raw = topic.strip()
        if not raw:
            return (
                "Tell me what the post should be about—for example: "
                "“write a blog post about learning guitar as an adult.”"
            )
        lead = raw[0].upper() + raw[1:] if raw else "This topic"
        title = raw[:80].strip()
        title = title[0].upper() + title[1:] if title else "Your topic"

        return (
            f"# {title}\n\n"
            f"{lead} is one of those topics readers search for when they want clarity, not hype. "
            f"This draft gives you a voice-ready structure—swap in your stories, numbers, and opinion.\n\n"
            f"## Opening\n\n"
            f"If you’ve ever wondered where to start with {lead}, you’re not alone. "
            f"The goal of this post is simple: leave readers with one or two decisions they can act on this week.\n\n"
            f"## What matters most\n\n"
            f"Start with the idea that trips people up most often about {lead}. "
            f"Name it plainly, then explain why it matters in everyday terms. "
            f"One short example beats five abstract bullet points.\n\n"
            f"## A practical path forward\n\n"
            f"1. **Define success** — What should the reader be able to do after they finish reading?\n"
            f"2. **Share the process** — Steps, pitfalls, or a checklist tied to {lead}.\n"
            f"3. **Invite reflection** — A question or prompt so the post feels like a conversation.\n\n"
            f"## Close with momentum\n\n"
            f"End with a single next step: a resource to try, a habit to test, or a question to answer in the comments. "
            f"That’s what turns a post about {lead} from “nice read” into something useful.\n\n"
            f"---\n"
            f"*Edit freely—add your voice, data, and links; this is your draft to own.*"
        )

    def _try_rule_based_draft(self, last_message: str) -> Optional[str]:
        """
        If the user asked for written content and named a topic, return draft text.
        If they asked to write but gave no topic, return a one-line nudge.
        """
        topic = self._extract_topic_for_draft(last_message)
        wants = self._wants_written_draft(last_message)

        if wants and topic:
            return self._generate_blog_draft(topic)
        if wants and not topic:
            return (
                "I can draft that—tell me the topic in one line, e.g. "
                "“write a blog post about meal prep for night shifts.”"
            )
        # Implicit topic: long descriptive message (user pasted a theme)
        if not wants and topic and len(last_message.strip()) >= 60:
            return self._generate_blog_draft(topic)
        return None

    def get_writing_suggestions(self, content: str) -> Dict:
        """
        Analyze content and provide writing suggestions

        Args:
            content: The blog post content to analyze

        Returns:
            Dictionary with suggestions and improvements
        """
        try:
            suggestions = []

            # Basic content analysis
            word_count = len(content.split())
            sentence_count = len(re.split(r'[.!?]+', content))
            avg_sentence_length = word_count / max(sentence_count, 1)

            # Length-based suggestions
            if word_count < 300:
                suggestions.append("Consider expanding your content. Most blog posts benefit from 500-1000 words for better SEO and reader engagement.")
            elif word_count > 2000:
                suggestions.append("Your post is quite long. Consider breaking it into multiple parts or using subheadings to improve readability.")

            # Sentence length analysis
            if avg_sentence_length > 25:
                suggestions.append("Some sentences are quite long. Try breaking them into shorter, more digestible sentences.")
            elif avg_sentence_length < 10:
                suggestions.append("Your sentences are quite short. Consider combining some for better flow.")

            # Keyword analysis (basic)
            common_words = ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']
            words = re.findall(r'\b\w+\b', content.lower())
            filtered_words = [word for word in words if word not in common_words and len(word) > 3]
            word_freq = {}
            for word in filtered_words:
                word_freq[word] = word_freq.get(word, 0) + 1

            top_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5]
            if top_keywords:
                suggestions.append(f"Your main topics appear to be: {', '.join([kw[0] for kw in top_keywords[:3]])}. Consider optimizing these as keywords.")

            # Structure analysis
            if 'introduction' not in content.lower() and 'intro' not in content.lower():
                suggestions.append("Consider adding a clear introduction to hook readers and set expectations.")

            if 'conclusion' not in content.lower() and 'summary' not in content.lower():
                suggestions.append("Consider adding a conclusion to summarize key points and provide closure.")

            # Random additional suggestions
            random_suggestions = [
                "Use bullet points or numbered lists to break up long paragraphs.",
                "Include relevant images or diagrams to enhance understanding.",
                "Add internal links to your other related posts.",
                "Consider adding a table of contents for longer posts.",
                "Use bold or italic formatting to emphasize key points."
            ]

            # Add 2-3 random suggestions
            suggestions.extend(random.sample(random_suggestions, min(3, len(random_suggestions))))

            return {
                'success': True,
                'suggestions': '\n\n'.join(f"• {suggestion}" for suggestion in suggestions)
            }

        except Exception as e:
            return {
                'success': False,
                'error': f"Analysis failed: {str(e)}"
            }

    def generate_outline(self, topic: str, style: str = "informative") -> Dict:
        """
        Generate a blog post outline for a given topic

        Args:
            topic: The blog post topic
            style: The writing style (informative, entertaining, technical, narrative)

        Returns:
            Dictionary with outline
        """
        try:
            template = self.outline_templates.get(style, self.outline_templates['informative'])

            outline = f"# Blog Post Outline: {topic}\n\n"
            outline += f"**Style:** {style.title()}\n\n"
            outline += "## Structure:\n\n"

            for i, section in enumerate(template, 1):
                outline += f"{i}. **{section}**\n"

            outline += "\n## Writing Tips:\n"
            outline += "• Start each section with a clear topic sentence\n"
            outline += "• Use transitions between sections\n"
            outline += "• Include specific examples or evidence\n"
            outline += "• End with actionable takeaways\n"
            outline += f"• Target word count: 800-1200 words for {style} style"

            return {
                'success': True,
                'outline': outline
            }

        except Exception as e:
            return {
                'success': False,
                'error': f"Outline generation failed: {str(e)}"
            }

    def improve_text(self, text: str, improvement_type: str = "clarity") -> Dict:
        """
        Improve text based on specific criteria

        Args:
            text: Text to improve
            improvement_type: Type of improvement (clarity, conciseness, engagement, tone, grammar)

        Returns:
            Dictionary with improved text
        """
        try:
            suggestions = self.suggestions_db.get(improvement_type, self.suggestions_db['clarity'])

            # For now, return suggestions rather than actually modifying text
            # This keeps it simple and educational
            improvement_guide = f"**Improvement Focus: {improvement_type.title()}**\n\n"
            improvement_guide += "Here are specific suggestions to improve your text:\n\n"

            for suggestion in random.sample(suggestions, min(3, len(suggestions))):
                improvement_guide += f"• {suggestion}\n"

            improvement_guide += "\n**Original Text:**\n" + text[:500] + ("..." if len(text) > 500 else "")

            return {
                'success': True,
                'improved_text': improvement_guide
            }

        except Exception as e:
            return {
                'success': False,
                'error': f"Text improvement failed: {str(e)}"
            }

    def generate_seo_suggestions(self, title: str, content: str) -> Dict:
        """
        Generate SEO suggestions for a blog post

        Args:
            title: Blog post title
            content: Blog post content

        Returns:
            Dictionary with SEO suggestions
        """
        try:
            suggestions = []

            # Title analysis
            if len(title) < 30:
                suggestions.append("Consider making your title longer (30-60 characters) for better click-through rates.")
            elif len(title) > 60:
                suggestions.append("Your title might be too long. Consider shortening it for better display in search results.")

            # Content analysis
            word_count = len(content.split())
            if word_count < 300:
                suggestions.append("Your content is quite short. Aim for 500-2000 words for better SEO performance.")
            elif word_count > 2500:
                suggestions.append("Your content is quite long. Consider breaking it into multiple parts.")

            # Keyword analysis (basic)
            words = re.findall(r'\b\w+\b', content.lower())
            common_words = ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']
            filtered_words = [word for word in words if word not in common_words and len(word) > 3]
            word_freq = {}
            for word in filtered_words:
                word_freq[word] = word_freq.get(word, 0) + 1

            top_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:3]
            if top_keywords:
                suggestions.append(f"Focus on these potential keywords: {', '.join([kw[0] for kw in top_keywords])}")

            # Structure suggestions
            if content.count('h1') == 0 and content.count('h2') == 0:
                suggestions.append("Add heading tags (H1, H2, H3) to structure your content for better SEO.")

            if 'img' not in content.lower():
                suggestions.append("Consider adding relevant images with alt text for better engagement and SEO.")

            if len(content.split('.')) < 10:
                suggestions.append("Break up your content into more paragraphs for better readability.")

            # Meta suggestions
            suggestions.append("Ensure your title includes your main keyword.")
            suggestions.append("Write a compelling meta description (150-160 characters).")
            suggestions.append("Include internal links to your other relevant posts on your site.")

            return {
                'success': True,
                'seo_suggestions': '\n\n'.join(f"• {suggestion}" for suggestion in suggestions)
            }

        except Exception as e:
            return {
                'success': False,
                'error': f"SEO analysis failed: {str(e)}"
            }

    def chat(self, messages: List[Dict]) -> Dict:
        """
        Have a multi-turn conversation with the AI agent

        Args:
            messages: List of message dictionaries with 'role' and 'content'

        Returns:
            Dictionary with assistant response
        """
        try:
            # Get the last user message
            last_message = ""
            for msg in reversed(messages):
                if msg['role'] == 'user':
                    last_message = msg['content']
                    break

            # Actual draft text when user names a topic (works without loading an LLM)
            draft = self._try_rule_based_draft(last_message)
            if draft is not None:
                return {'success': True, 'message': draft}

            # Hugging Face model: answer questions / expand ideas
            if self.model_loaded and HUGGINGFACE_AVAILABLE:
                prompt = f"""You are a helpful writing assistant for bloggers. A user asked: "{last_message}"

Write a helpful reply. If they need a blog post, offer a short sample paragraph plus 2-3 bullet tips. Stay under 220 words.

Response:"""
                response = self.generate_response(
                    prompt, max_length=280, user_message=last_message
                )
                response = self._clean_response(response)
                if len(response) < 20 or "I understand" in response:
                    response = self._fallback_response(last_message)
                return {'success': True, 'message': response}

            return {'success': True, 'message': self._fallback_response(last_message)}

        except Exception as e:
            return {
                'success': False,
                'error': f"Chat failed: {str(e)}"
            }

    def _clean_response(self, response: str) -> str:
        """Clean up AI-generated responses to make them more readable and relevant"""
        if not response:
            return "What do you need?"
        
        response = response.strip()
        
        # Remove the prompt prefix if it appears in the response
        unwanted_prefixes = [
            "Response:",
            "Assistant:",
            "AI:",
            "Writing Assistant:",
            "Here's what I think:",
            "Let me help you with that:",
            "You are a helpful writing assistant",
            "Please provide a clear",
        ]
        
        for prefix in unwanted_prefixes:
            if response.startswith(prefix):
                response = response[len(prefix):].strip()
        
        # Remove excessive newlines and normalize spacing
        response = re.sub(r'\n\s*\n\s*\n+', '\n\n', response)
        response = re.sub(r'\s+', ' ', response)
        
        # Split into sentences and filter out bad ones
        sentences = re.split(r'(?<=[.!?])\s+', response)
        cleaned_sentences = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Skip rambling or incoherent sentences
            bad_patterns = [
                'moron', 'hated', 'complete', 'would make everyone',
                'other people\'s pages', 'not a reliable',
                'etc.', 'and so', 'so on and so forth'
            ]
            
            if any(pattern in sentence.lower() for pattern in bad_patterns):
                continue
            
            # Skip sentences that don't relate to writing/blogging
            if len(sentence) > 20:
                good_keywords = ['write', 'blog', 'content', 'post', 'article', 'help', 'suggest', 
                                'improve', 'edit', 'seo', 'reader', 'audience', 'topic', 'title',
                                'engaging', 'clear', 'structure', 'paragraph', 'headline']
                if not any(word in sentence.lower() for word in good_keywords):
                    # Skip if too long and doesn't mention writing-related topics
                    if len(cleaned_sentences) > 0:  # But keep at least one sentence
                        continue
            
            cleaned_sentences.append(sentence)
        
        response = ' '.join(cleaned_sentences[:5])  # Limit to first 5 sentences max
        
        # Ensure response is not too short
        if len(response) < 15:
            return "Got it. What do you need help with?"
        
        # Ensure response is not too long
        if len(response) > 400:
            response = response[:400] + "..."
        
        return response


# Create a singleton instance
_agent_instance = None

def get_agent():
    """Get or create the AI agent instance"""
    global _agent_instance
    if _agent_instance is None:
        # Try to use a better model if available
        model_name = os.getenv('AI_MODEL', 'gpt2')
        _agent_instance = BlogAIAgent(model_name)
    return _agent_instance
