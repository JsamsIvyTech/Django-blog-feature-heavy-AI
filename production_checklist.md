# Django Blog Production Deployment Checklist

## 🔒 Security Settings

### 1. Update settings.py for production
```python
import os
from pathlib import Path

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'your-very-long-secret-key-here')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com', 'localhost']

# Security settings
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
X_FRAME_OPTIONS = 'DENY'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'blog_db'),
        'USER': os.environ.get('DB_USER', 'blog_user'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'your_db_password'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}

# Email configuration
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = os.environ.get('EMAIL_PORT', 587)
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', 'your-email@gmail.com')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', 'your-app-password')
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'noreply@yourdomain.com')

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Static files
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
```

### 2. Create .env file
```bash
DJANGO_SECRET_KEY=your-very-long-secret-key-here
DB_NAME=blog_db
DB_USER=blog_user
DB_PASSWORD=your_secure_db_password
DB_HOST=localhost
DB_PORT=5432
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

## 🌐 Deployment Options

### Option 1: Docker Deployment
Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "config.wsgi:application"]
```

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DJANGO_SECRET_KEY=${DJANGO_SECRET_KEY}
      - DB_NAME=${DB_NAME}
      - DB_USER=${DB_USER}
      - DB_PASSWORD=${DB_PASSWORD}
      - DB_HOST=db
    depends_on:
      - db
    volumes:
      - media_volume:/app/media

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=${DB_NAME}
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
  media_volume:
```

### Option 2: Traditional Server Deployment
```bash
# Install dependencies
sudo apt update
sudo apt install python3-pip python3-venv nginx postgresql postgresql-contrib

# Setup virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Setup PostgreSQL
sudo -u postgres createdb blog_db
sudo -u postgres createuser blog_user

# Collect static files
python manage.py collectstatic --noinput

# Setup Gunicorn
pip install gunicorn
gunicorn --bind 0.0.0.0:8000 config.wsgi:application

# Setup Nginx
sudo nano /etc/nginx/sites-available/blog
```

### Option 3: PaaS Deployment (Heroku, DigitalOcean, etc.)

#### Heroku deployment:
```bash
# Create Procfile
echo "web: gunicorn config.wsgi:application" > Procfile

# Create runtime.txt
echo "python-3.11.0" > runtime.txt

# Install Heroku CLI and deploy
heroku create your-blog-name
heroku config:set DJANGO_SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
heroku config:set DEBUG=False
git push heroku main
```

## 🚀 Performance Optimization

### 1. Database Optimization
```python
# Add indexes to models
class Post(models.Model):
    # ... existing fields ...
    
    class Meta:
        indexes = [
            models.Index(fields=['published', '-created_at']),
            models.Index(fields=['slug']),
            models.Index(fields=['author', '-created_at']),
        ]
```

### 2. Caching
```python
# Add to settings.py
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}

# Cache middleware
MIDDLEWARE = [
    'django.middleware.cache.UpdateCacheMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.cache.FetchFromCacheMiddleware',
    # ... other middleware
]

# Cache settings
CACHE_MIDDLEWARE_ALIAS = 'default'
CACHE_MIDDLEWARE_SECONDS = 600
CACHE_MIDDLEWARE_KEY_PREFIX = 'blog'
```

### 3. Static File Optimization
```python
# Minify CSS/JS
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'

# Enable compression
MIDDLEWARE += [
    'django.middleware.gzip.GZipMiddleware',
]
```

## 📊 Monitoring & Logging

### 1. Logging Configuration
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'django.log'),
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
}
```

### 2. Error Tracking (Sentry)
```python
# Add to requirements.txt
# sentry-sdk

# Add to settings.py
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="YOUR_SENTRY_DSN",
    integrations=[DjangoIntegration()],
    traces_sample_rate=1.0,
    send_default_pii=True
)
```

## 🔧 Additional Production Settings

### 1. Create wsgi.py
```python
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()
```

### 2. Create gunicorn.conf.py
```python
# gunicorn.conf.py
bind = "0.0.0.0:8000"
workers = 4
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2
max_requests = 1000
max_requests_jitter = 100
preload_app = True
```

### 3. Production Commands
```bash
# Create production database
python manage.py migrate --run-syncdb

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput

# Load initial data (optional)
python manage.py loaddata initial_data.json

# Run server
gunicorn config.wsgi:application --config gunicorn.conf.py
```

## 🌍 Domain & SSL Setup

### 1. Domain Configuration
- Point your domain to your server IP
- Configure DNS records (A record, CNAME for www)

### 2. SSL Certificate
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

## 📱 Mobile Optimization

### 1. Responsive Design Checks
- Test on various devices
- Ensure mobile navigation works
- Optimize images for mobile

### 2. Performance Optimization
- Lazy load images
- Optimize CSS/JS delivery
- Use CDN for static assets

## 🔐 Security Best Practices

### 1. Regular Updates
```bash
# Update dependencies regularly
pip install --upgrade -r requirements.txt

# Check for security vulnerabilities
pip install safety
safety check
```

### 2. Backup Strategy
```bash
# Database backup
pg_dump blog_db > backup_$(date +%Y%m%d).sql

# Media files backup
rsync -av media/ backup/media_$(date +%Y%m%d)/
```

## 🚀 Launch Checklist

- [ ] All environment variables set
- [ ] Database configured and migrated
- [ ] Static files collected
- [ ] SSL certificate installed
- [ ] Domain pointing correctly
- [ ] Monitoring setup
- [ ] Backup strategy in place
- [ ] Error tracking configured
- [ ] Performance testing completed
- [ ] Security audit performed
