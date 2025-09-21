#!/bin/bash

# Yoronaur Development Setup Script
# This script sets up the development environment for Yoronaur

set -e

echo "🚀 Setting up Yoronaur development environment..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check if pnpm is installed
if ! command -v pnpm &> /dev/null; then
    echo "📦 Installing pnpm..."
    npm install -g pnpm
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p uploads
mkdir -p backend/uploads
mkdir -p frontend/.next

# Copy environment files if they don't exist
echo "⚙️ Setting up environment variables..."
if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env
    echo "✅ Created backend/.env from example"
fi

if [ ! -f frontend/.env.local ]; then
    cat > frontend/.env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_URL=http://localhost:3000
NEXT_PUBLIC_GOOGLE_CLIENT_ID=your-google-client-id
EOF
    echo "✅ Created frontend/.env.local"
fi

# Install dependencies
echo "📦 Installing dependencies..."

# Backend dependencies
cd backend
pip install -r requirements.txt
cd ..

# Frontend dependencies
cd frontend
pnpm install
cd ..

# Shared dependencies
cd shared
pnpm install
pnpm build
cd ..

# Root dependencies
pnpm install

echo "🐳 Starting Docker services..."
docker-compose -f docker-compose.dev.yml up -d postgres redis

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Run database migrations
echo "🗃️ Running database migrations..."
cd backend
python -c "
import asyncio
from app.core.database import init_db

async def run_migrations():
    await init_db()
    print('Database migrations completed!')

asyncio.run(run_migrations())
"
cd ..

echo "✅ Development environment setup complete!"
echo ""
echo "To start the development servers:"
echo "  Backend:  cd backend && uvicorn app.main:app --reload"
echo "  Frontend: cd frontend && pnpm dev"
echo ""
echo "Or use Docker:"
echo "  docker-compose -f docker-compose.dev.yml up"
echo ""
echo "🌟 Happy coding!"