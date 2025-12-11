#!/bin/bash

set -e

echo "🚀 Starting Exam Proctoring AI locally..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Build and start services
echo "📦 Building Docker images..."
docker-compose build

echo "🔧 Starting services..."
docker-compose up -d

echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo "🏥 Checking service health..."

if docker-compose ps | grep -q "postgres.*Up"; then
    echo "✅ PostgreSQL is running"
else
    echo "❌ PostgreSQL failed to start"
fi

if docker-compose ps | grep -q "redis.*Up"; then
    echo "✅ Redis is running"
else
    echo "❌ Redis failed to start"
fi

if docker-compose ps | grep -q "rabbitmq.*Up"; then
    echo "✅ RabbitMQ is running"
else
    echo "❌ RabbitMQ failed to start"
fi

if docker-compose ps | grep -q "backend.*Up"; then
    echo "✅ Backend is running"
else
    echo "❌ Backend failed to start"
fi

if docker-compose ps | grep -q "ai-service.*Up"; then
    echo "✅ AI Service is running"
else
    echo "❌ AI Service failed to start"
fi

if docker-compose ps | grep -q "frontend.*Up"; then
    echo "✅ Frontend is running"
else
    echo "❌ Frontend failed to start"
fi

echo ""
echo "🎉 All services are up!"
echo ""
echo "📍 Access points:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8080"
echo "   AI API:    http://localhost:8000"
echo "   RabbitMQ:  http://localhost:15672 (guest/guest)"
echo ""
echo "📋 View logs with: docker-compose logs -f [service-name]"
echo "🛑 Stop services with: docker-compose down"
