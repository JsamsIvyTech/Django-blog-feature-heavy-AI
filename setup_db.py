#!/usr/bin/env python
"""
Setup script for creating a superuser and sample data
Run with: python manage.py shell < setup.py
Or: python setup_db.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from blog.models import Post
from django.utils.text import slugify

# Create superuser if it doesn't exist
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser(
        username='admin',
        email='admin@example.com',
        password='admin123'
    )
    print("✓ Superuser 'admin' created with password 'admin123'")
else:
    print("✓ Superuser 'admin' already exists")

# Create test user
if not User.objects.filter(username='testuser').exists():
    test_user = User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='test123',
        first_name='Test',
        last_name='User'
    )
    print("✓ Test user 'testuser' created")
else:
    print("✓ Test user 'testuser' already exists")
    test_user = User.objects.get(username='testuser')

# Create sample blog post
if not Post.objects.filter(title='Welcome to Django Blog with AI').exists():
    post = Post.objects.create(
        author=test_user,
        title='Welcome to Django Blog with AI',
        slug=slugify('Welcome to Django Blog with AI'),
        content='''
# Welcome to Our Blog

This is a sample blog post created with our Django Blog platform powered by AI assistance.

## Features

- **AI Writing Assistant**: Get real-time suggestions for improving your writing
- **SEO Optimization**: AI helps you optimize your posts for search engines
- **Content Outlining**: Generate outlines automatically
- **Grammar & Tone**: Fix grammar issues and adjust the tone of your writing

## Getting Started

1. Create your own account
2. Write your first blog post
3. Use the AI assistant to improve your content
4. Publish and share with the world!

## About This Project

This blog platform combines the power of Django with OpenAI's GPT models to provide writers 
with intelligent assistance while composing blog posts. The AI agent can suggest improvements, 
check SEO, generate outlines, and much more.

Enjoy writing!
        '''.strip(),
        excerpt='A sample post introducing our Django Blog platform with AI assistance',
        published=True
    )
    print("✓ Sample blog post created")
else:
    print("✓ Sample blog post already exists")

print("\n" + "="*60)
print("Setup Complete!")
print("="*60)
print("\nAdmin Credentials:")
print("  Username: admin")
print("  Password: admin123")
print("\nTest User Credentials:")
print("  Username: testuser")
print("  Password: test123")
print("\nYou can now run:")
print("  python manage.py runserver")
print("\nThen visit:")
print("  http://localhost:8000/")

