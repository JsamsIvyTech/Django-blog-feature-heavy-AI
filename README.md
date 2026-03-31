# Django Blog with AI Writing Assistant

A modern, feature-rich blog platform built with Django and powered by OpenAI's GPT models. This application provides writers with intelligent AI assistance to improve their content quality, optimize for SEO, and enhance their writing process.

## Features

### 📝 Blog Management
- **Create, Read, Update, Delete Posts**: Full CRUD operations for blog posts
- **Draft Support**: Save drafts before publishing
- **Rich Publishing Options**: Publish immediately or save as draft
- **Featured Images**: Add images to your blog posts
- **Comments System**: Moderated comments on published posts
- **Author Management**: Track post authors and manage permissions

### 🤖 AI Writing Assistant
- **Writing Suggestions**: Get AI-powered suggestions to improve your content
- **SEO Optimization**: Automatic SEO recommendations for better search visibility
- **Content Outlines**: Generate detailed outlines for new posts
- **Text Improvement**: 
  - Clarity enhancement
  - Conciseness improvement
  - Engagement boost
  - Tone adjustment
  - Grammar checking
- **AI Conversations**: Multi-turn conversations with the AI agent
- **Chat Support**: Real-time AI chat integrated in the blog editor

### 🔌 REST API
- Complete RESTful API for all blog operations
- ViewSets for Posts, Drafts, and AI Conversations
- Pagination and filtering support
- Token authentication ready

### 🎨 User Interface
- Bootstrap 5 responsive design
- Modern, clean interface
- Intuitive navigation
- Sticky AI assistant sidebar
- Beautiful post listings and detail views
- Mobile-friendly templates

## Tech Stack

- **Backend**: Django 6.0.3
- **API**: Django REST Framework 3.17.1
- **AI Integration**: OpenAI API (GPT-3.5-turbo or GPT-4)
- **Frontend**: Bootstrap 5, Vanilla JavaScript
- **Database**: SQLite (default), PostgreSQL compatible
- **Image Processing**: Pillow

## Installation

### Prerequisites
- Python 3.8+
- pip
- Virtual Environment (recommended)

### Step 1: Clone and Setup Environment

```bash
cd /home/jacksams/PyCharmMiscProject
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

Copy the example environment file and update with your settings:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
# Django Settings
DEBUG=True
SECRET_KEY=your-secret-key-here

# OpenAI Settings (REQUIRED for AI features)
OPENAI_API_KEY=sk-your-actual-api-key-here
OPENAI_MODEL=gpt-3.5-turbo  # or gpt-4 if you have access
```

### Step 4: Initialize Database

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser and sample data
python setup_db.py
```

This will create:
- **Admin User**: username=`admin`, password=`admin123`
- **Test User**: username=`testuser`, password=`test123`
- **Sample Blog Post**: A welcome post to get you started

### Step 5: Run Development Server

```bash
python manage.py runserver
```

The application will be available at:
- **Blog**: http://localhost:8000/
- **Admin Panel**: http://localhost:8000/admin/
- **API**: http://localhost:8000/api/

## Usage

### Creating a Blog Post

1. **Login** with your credentials
2. Click **"New Post"** in the navigation
3. **Fill in the form**:
   - Title
   - Excerpt (optional)
   - Content (main body)
   - Featured Image (optional)
4. **Use AI Assistant**:
   - Click "Get Suggestions" to improve your writing
   - Use "Generate Outline" to structure your content
   - Try "Improve Text" for specific improvements
   - Check "SEO Suggestions" before publishing
5. **Publish** your post

### Using the AI Assistant

#### Writing Suggestions
1. Write some content
2. Click "Get Suggestions"
3. AI analyzes and provides improvement recommendations

#### Generate Outline
1. Enter your post topic
2. Select writing style (informative, entertaining, technical, narrative)
3. AI generates a detailed outline

#### Improve Text
1. Paste or write text
2. Choose improvement type:
   - **Clarity**: Make the text clearer
   - **Conciseness**: Remove redundancy
   - **Engagement**: Make it more interesting
   - **Tone**: Adjust professionalism level
   - **Grammar**: Fix grammar and structure
3. Get improved version

#### SEO Suggestions
1. Enter your title and content
2. AI provides SEO recommendations for:
   - Keyword optimization
   - Meta descriptions
   - Heading structure
   - Internal linking opportunities
   - Readability improvements

### API Endpoints

#### Blog Posts
```
GET    /api/posts/                    # List all published posts
POST   /api/posts/                    # Create new post (authenticated)
GET    /api/posts/{id}/               # Get post detail
PUT    /api/posts/{id}/               # Update post
DELETE /api/posts/{id}/               # Delete post
GET    /api/posts/{id}/comments/      # Get post comments
POST   /api/posts/{id}/comments/      # Add comment
```

#### Drafts
```
GET    /api/drafts/                   # List user's drafts
POST   /api/drafts/                   # Create new draft
GET    /api/drafts/{id}/              # Get draft detail
PUT    /api/drafts/{id}/              # Update draft
DELETE /api/drafts/{id}/              # Delete draft
```

#### AI Conversations
```
GET    /api/ai/conversations/                              # List conversations
POST   /api/ai/conversations/                              # Create conversation
GET    /api/ai/conversations/{id}/                         # Get conversation
POST   /api/ai/conversations/{id}/chat/                    # Send message to AI
POST   /api/ai/conversations/{id}/suggest-improvements/   # Get suggestions
POST   /api/ai/conversations/{id}/generate-outline/       # Generate outline
POST   /api/ai/conversations/{id}/improve-text/           # Improve text
POST   /api/ai/conversations/{id}/seo-suggestions/        # Get SEO suggestions
```

## Project Structure

```
PyCharmMiscProject/
├── config/                      # Django configuration
│   ├── settings.py             # Main settings
│   ├── urls.py                 # URL routing
│   └── wsgi.py                 # WSGI application
├── blog/                        # Blog app
│   ├── models.py               # Post, Comment, Draft models
│   ├── views.py                # Views and ViewSets
│   ├── serializers.py          # DRF serializers
│   ├── admin.py                # Admin configuration
│   ├── urls.py                 # Blog URL patterns
│   └── migrations/             # Database migrations
├── ai_agent/                    # AI Agent app
│   ├── models.py               # AIConversation, AIMessage models
│   ├── views.py                # AI ViewSets
│   ├── serializers.py          # AI serializers
│   ├── agent.py                # BlogAIAgent implementation
│   ├── admin.py                # Admin configuration
│   └── migrations/             # Database migrations
├── templates/                   # HTML templates
│   ├── base.html               # Base template
│   └── blog/
│       ├── post_list.html      # Post listing
│       ├── post_detail.html    # Post detail view
│       └── post_form.html      # Post creation/editing
├── static/                      # Static files
│   ├── css/                    # Stylesheets
│   └── js/                     # JavaScript files
├── manage.py                    # Django management script
├── requirements.txt             # Project dependencies
├── .env.example                # Environment variables template
└── setup_db.py                 # Database setup script
```

## Configuration

### Django Settings

Key settings in `config/settings.py`:

```python
# Debug mode (set to False in production)
DEBUG = True

# Installed apps
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'blog',
    'ai_agent',
]

# Rest Framework
REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 10,
}

# Media files
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

### AI Agent Configuration

Edit the system prompt in `ai_agent/agent.py` to customize AI behavior:

```python
self.system_prompt = """You are an expert blog writing assistant..."""
```

## OpenAI Integration

The AI agent uses OpenAI's API. Ensure you have:

1. **API Key**: Get from [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. **Model Access**: GPT-3.5-turbo (default) or GPT-4 (if available)
3. **Account Credits**: Sufficient API balance for requests

Set your API key in `.env`:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

## Admin Panel

Access the Django admin panel at `/admin/`:

- **Users**: Manage user accounts and permissions
- **Posts**: View, edit, and delete blog posts
- **Comments**: Moderate comments, approve/disapprove
- **Drafts**: Manage draft posts
- **AI Conversations**: View AI interaction history

## Customization

### Change AI Model

Edit `ai_agent/agent.py`:
```python
self.model = 'gpt-4'  # Change from gpt-3.5-turbo
```

### Modify Templates

All templates are in the `templates/` directory. Customize HTML/CSS as needed.

### Add Custom Fields to Posts

Edit `blog/models.py` and add new fields to the `Post` model, then create migrations.

### Change Blog Styling

Edit `templates/base.html` and modify the `<style>` section or link external CSS.

## Troubleshooting

### Issue: "OPENAI_API_KEY not found"
**Solution**: Make sure `.env` file is created and contains your OpenAI API key.

### Issue: "Port 8000 already in use"
**Solution**: Run on a different port:
```bash
python manage.py runserver 8001
```

### Issue: Database errors after migrations
**Solution**: Delete `db.sqlite3` and run:
```bash
python manage.py migrate
python setup_db.py
```

### Issue: Images not showing
**Solution**: Run:
```bash
python manage.py collectstatic
```

## Development Workflow

1. **Create a branch** for your feature
2. **Make changes** to models, views, or templates
3. **Run migrations** if you modified models:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
4. **Test** your changes locally
5. **Commit** and push your changes

## Deployment

For production deployment:

1. **Set DEBUG = False** in settings.py
2. **Configure ALLOWED_HOSTS** with your domain
3. **Use environment variables** for sensitive data
4. **Set up proper database** (PostgreSQL recommended)
5. **Configure static/media files** with CDN or web server
6. **Use HTTPS** with proper SSL certificates
7. **Run collectstatic**:
   ```bash
   python manage.py collectstatic --noinput
   ```

## API Example

### Using the Blog API

```bash
# Get all posts
curl http://localhost:8000/api/posts/

# Create a post (requires authentication)
curl -X POST http://localhost:8000/api/posts/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My First Post",
    "content": "This is my first blog post...",
    "excerpt": "My first post",
    "published": true
  }'

# Get AI suggestions
curl -X POST http://localhost:8000/api/ai/conversations/1/suggest-improvements/ \
  -H "Content-Type: application/json" \
  -d '{"content": "Your blog post content here..."}'
```

## Contributing

To contribute to this project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
- Check the troubleshooting section
- Review Django documentation: https://docs.djangoproject.com/
- Check OpenAI API docs: https://platform.openai.com/docs/

## Future Enhancements

- [ ] Multi-language support
- [ ] Advanced analytics
- [ ] Social media integration
- [ ] Email notifications
- [ ] WebSocket support for real-time chat
- [ ] Content versioning and history
- [ ] Advanced caching strategies
- [ ] Rate limiting for AI requests
- [ ] Custom user profiles
- [ ] Tags and categories

---

**Built with Django + OpenAI 🚀**

