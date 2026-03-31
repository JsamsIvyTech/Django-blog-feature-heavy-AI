# Quick Start Guide - Django Blog with AI

## 🚀 Get Started in 5 Minutes

### 1. Navigate to Project Directory
```bash
cd /home/jacksams/PyCharmMiscProject
```

### 2. Activate Virtual Environment
```bash
source .venv/bin/activate
# On Windows: .venv\Scripts\activate
```

### 3. Configure AI (Important!)
Edit your `.env` file and add your OpenAI API key:
```bash
nano .env
```

Add or update:
```env
OPENAI_API_KEY=sk-your-actual-api-key-here
OPENAI_MODEL=gpt-3.5-turbo
```

Get your API key from: https://platform.openai.com/api-keys

### 4. Run the Development Server
```bash
python manage.py runserver
```

You should see:
```
Starting development server at http://127.0.0.1:8000/
```

### 5. Access the Application

| URL | Purpose | Login |
|-----|---------|-------|
| http://localhost:8000/ | Blog Homepage | No |
| http://localhost:8000/admin/ | Admin Panel | Yes* |
| http://localhost:8000/api/ | API Browsable Interface | Optional |

\* Default credentials:
- Username: `admin`
- Password: `admin123`

## 📝 Your First Blog Post

1. **Click "New Post"** in navigation
2. **Fill in the form:**
   - Title: "My First AI-Assisted Post"
   - Content: "Write your content here..."
   - Excerpt: "A brief summary..."
3. **Use AI features:**
   - Click "Get Suggestions" → AI analyzes your writing
   - Click "SEO Check" → Get SEO recommendations
   - Click "Improve Text" → Choose improvement type
4. **Publish:** Check "Publish this post immediately" and save

## 🤖 Using the AI Assistant

### In the Blog Editor:

#### Get Writing Suggestions
- Writes your post content
- Click "Get Suggestions"
- AI provides improvements for clarity, engagement, etc.

#### Generate an Outline
- Enter your topic (e.g., "How to Learn Django")
- Select style (Informative, Entertaining, Technical, Narrative)
- AI generates a detailed outline

#### Improve Text
- Paste text you want to improve
- Choose type: Clarity, Conciseness, Engagement, Tone, or Grammar
- Get improved version instantly

#### SEO Check
- Fill in title and content
- AI provides SEO optimization suggestions
- Improve keywords, meta descriptions, heading structure

### Chat with AI

- Click the **AI Chat Button** (bottom right)
- Ask any writing-related questions
- Multi-turn conversations for detailed assistance

## 🔌 Testing the API

### Using curl or Postman:

```bash
# List all blog posts
curl http://localhost:8000/api/posts/

# Create a comment
curl -X POST http://localhost:8000/api/posts/welcome-to-django-blog-with-ai/comments/ \
  -H "Content-Type: application/json" \
  -d '{
    "author": "Your Name",
    "email": "you@example.com",
    "content": "Great post!"
  }'

# Get AI suggestions (authenticated)
curl -X POST http://localhost:8000/api/ai/conversations/ \
  -H "Content-Type: application/json" \
  -d '{"title": "My Conversation"}'
```

## 📁 Project Structure at a Glance

```
PyCharmMiscProject/
├── blog/              ← Blog app (posts, comments, drafts)
├── ai_agent/          ← AI features and conversations
├── config/            ← Django configuration
├── templates/         ← HTML templates
├── static/            ← CSS, JavaScript
├── db.sqlite3         ← Database (created on first run)
├── manage.py          ← Django management
├── requirements.txt   ← Project dependencies
├── .env               ← Your environment variables
└── README.md          ← Full documentation
```

## 🛠️ Common Commands

```bash
# Create database migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Run development server
python manage.py runserver

# Run on specific port
python manage.py runserver 8001

# Access Django shell
python manage.py shell

# Create another superuser
python manage.py createsuperuser

# Collect static files (production)
python manage.py collectstatic

# Run system checks
python manage.py check
```

## 🐛 Troubleshooting

### "I get API errors when using AI features"
→ Check your OpenAI API key in `.env`
→ Ensure you have account credits

### "Port 8000 is already in use"
→ Run on different port: `python manage.py runserver 8001`

### "I forgot the admin password"
→ Create a new one:
```bash
python manage.py changepassword admin
```

### "Templates not showing up"
→ Templates should be auto-discovered. If not:
```bash
python manage.py findstatic
```

## 📚 Learn More

- **Full Documentation**: See `README.md`
- **Django Docs**: https://docs.djangoproject.com/
- **OpenAI API**: https://platform.openai.com/docs/
- **Django REST Framework**: https://www.django-rest-framework.org/

## 💡 Tips

1. **Use drafts** before publishing to work with AI
2. **Check SEO suggestions** before publishing important posts
3. **Use the outline feature** for new topics
4. **Save frequently** - AI conversations are saved automatically
5. **Read admin comments** for moderation notes

## 🎯 Next Steps

1. ✅ Start the server
2. ✅ Write your first post
3. ✅ Use AI features to improve it
4. ✅ Publish it
5. ✅ Customize the templates and styles

---

**Need help?** Check the full README.md or visit the admin panel to explore all features.

**Happy blogging! 🎉**

