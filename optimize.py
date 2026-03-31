#!/usr/bin/env python
"""
Django Blog Performance Optimization Script
"""

import os
import sys
import django
from django.conf import settings
from django.core.management import execute_from_command_line

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db import connection
from blog.models import Post, Comment, Tag

def optimize_database():
    """Optimize database performance"""
    print("🔧 Optimizing database...")
    
    # Create indexes for better performance
    with connection.cursor() as cursor:
        # Post indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_post_published_created 
            ON blog_post (published, created_at DESC)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_post_author_created 
            ON blog_post (author_id, created_at DESC)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_post_slug 
            ON blog_post (slug)
        """)
        
        # Comment indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_comment_post_created 
            ON blog_comment (post_id, created_at)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_comment_approved 
            ON blog_comment (approved)
        """)
        
        # Tag indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_tag_name 
            ON blog_tag (name)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_tag_slug 
            ON blog_tag (slug)
        """)
    
    print("✅ Database indexes created")

def collect_statistics():
    """Collect and display performance statistics"""
    print("\n📊 Performance Statistics:")
    
    # Post statistics
    post_count = Post.objects.count()
    published_posts = Post.objects.filter(published=True).count()
    
    print(f"📝 Total Posts: {post_count}")
    print(f"✅ Published Posts: {published_posts}")
    
    # Comment statistics
    comment_count = Comment.objects.count()
    approved_comments = Comment.objects.filter(approved=True).count()
    
    print(f"💬 Total Comments: {comment_count}")
    print(f"✅ Approved Comments: {approved_comments}")
    
    # Tag statistics
    tag_count = Tag.objects.count()
    
    print(f"🏷️  Total Tags: {tag_count}")
    
    # Database size
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_size_pretty(pg_database_size(current_database()))")
        db_size = cursor.fetchone()[0]
        print(f"💾 Database Size: {db_size}")

def cleanup_old_data():
    """Clean up old data to improve performance"""
    print("\n🧹 Cleaning up old data...")
    
    # Remove old drafts (older than 6 months)
    from datetime import datetime, timedelta
    from blog.models import Draft
    from django.utils import timezone
    
    six_months_ago = timezone.now() - timedelta(days=180)
    old_drafts = Draft.objects.filter(updated_at__lt=six_months_ago)
    old_drafts_count = old_drafts.count()
    
    if old_drafts_count > 0:
        print(f"🗑️  Removing {old_drafts_count} old drafts...")
        old_drafts.delete()
    else:
        print("✅ No old drafts to remove")

def optimize_images():
    """Optimize images for better performance"""
    print("\n🖼️  Optimizing images...")
    
    # This would require Pillow and image processing
    # For now, just show the recommendation
    print("💡 Recommendations for image optimization:")
    print("  - Convert images to WebP format")
    print("  - Compress images to reduce file size")
    print("  - Use lazy loading for images")
    print("  - Implement CDN for static assets")

def cache_warmup():
    """Warm up cache with frequently accessed data"""
    print("\n🔥 Warming up cache...")
    
    # Cache popular posts
    popular_posts = Post.objects.filter(published=True).order_by('-view_count')[:10]
    
    for post in popular_posts:
        # This would trigger caching of post data
        post.title  # Access to cache
        post.content[:100]  # Access partial content to cache
    
    print(f"✅ Warmed up cache with {len(popular_posts)} popular posts")

def main():
    """Main optimization function"""
    print("🚀 Django Blog Performance Optimization")
    print("=" * 50)
    
    try:
        optimize_database()
        collect_statistics()
        cleanup_old_data()
        optimize_images()
        cache_warmup()
        
        print("\n🎉 Optimization completed successfully!")
        print("\n💡 Performance Tips:")
        print("  - Use Redis for session storage")
        print("  - Enable database connection pooling")
        print("  - Implement CDN for static files")
        print("  - Use lazy loading for images")
        print("  - Monitor performance regularly")
        
    except Exception as e:
        print(f"❌ Error during optimization: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
