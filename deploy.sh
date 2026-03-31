#!/bin/bash

# Django Blog Production Deployment Script
# This script helps deploy your blog to production

set -e

echo "🚀 Starting Django Blog Production Deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if .env file exists
if [ ! -f .env ]; then
    print_warning ".env file not found. Creating from template..."
    cp .env.example .env
    print_warning "Please edit .env file with your production settings before continuing."
    exit 1
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p logs media staticfiles

# Build and start services
print_status "Building Docker images..."
docker-compose build

print_status "Starting services..."
docker-compose up -d

# Wait for database to be ready
print_status "Waiting for database to be ready..."
sleep 10

# Run database migrations
print_status "Running database migrations..."
docker-compose exec web python manage.py migrate --settings=config.settings_production

# Collect static files
print_status "Collecting static files..."
docker-compose exec web python manage.py collectstatic --noinput --settings=config.settings_production

# Create superuser (interactive)
print_status "Creating superuser account..."
docker-compose exec web python manage.py createsuperuser --settings=config.settings_production

# Load initial templates
print_status "Loading initial blog templates..."
docker-compose exec web python -c "
from blog.template_views import initialize_default_templates
initialize_default_templates()
print('Default templates loaded successfully!')
"

# Check if services are running
print_status "Checking service status..."
docker-compose ps

# Show logs
print_status "Showing recent logs..."
docker-compose logs --tail=20 web

print_status "🎉 Deployment completed successfully!"
echo ""
echo "Your Django Blog is now running at: http://localhost"
echo "Admin panel: http://localhost/admin"
echo ""
echo "Next steps:"
echo "1. Create a superuser account if you haven't already"
echo "2. Configure your domain name and SSL certificate"
echo "3. Set up monitoring and backups"
echo "4. Test all features to ensure everything works"
echo ""
echo "To stop the application: docker-compose down"
echo "To view logs: docker-compose logs -f web"
echo "To restart: docker-compose restart web"
