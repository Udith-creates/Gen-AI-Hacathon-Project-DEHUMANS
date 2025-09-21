@echo off
echo 🚀 Setting up Yoronaur development environment...

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed. Please install Docker first.
    exit /b 1
)

REM Check if pnpm is installed
pnpm --version >nul 2>&1
if errorlevel 1 (
    echo 📦 Installing pnpm...
    npm install -g pnpm
)

REM Create necessary directories
echo 📁 Creating necessary directories...
if not exist "uploads" mkdir uploads
if not exist "backend\uploads" mkdir backend\uploads
if not exist "frontend\.next" mkdir frontend\.next

REM Copy environment files if they don't exist
echo ⚙️ Setting up environment variables...
if not exist "backend\.env" (
    copy "backend\.env.example" "backend\.env"
    echo ✅ Created backend\.env from example
)

if not exist "frontend\.env.local" (
    echo NEXT_PUBLIC_API_URL=http://localhost:8000> frontend\.env.local
    echo NEXT_PUBLIC_APP_URL=http://localhost:3000>> frontend\.env.local
    echo NEXT_PUBLIC_GOOGLE_CLIENT_ID=your-google-client-id>> frontend\.env.local
    echo ✅ Created frontend\.env.local
)

REM Install dependencies
echo 📦 Installing dependencies...

REM Backend dependencies
cd backend
pip install -r requirements.txt
cd ..

REM Frontend dependencies
cd frontend
call pnpm install
cd ..

REM Shared dependencies
cd shared
call pnpm install
call pnpm build
cd ..

REM Root dependencies
call pnpm install

echo 🐳 Starting Docker services...
docker-compose -f docker-compose.dev.yml up -d postgres redis

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

echo ✅ Development environment setup complete!
echo.
echo To start the development servers:
echo   Backend:  cd backend ^&^& python -m uvicorn app.main:app --reload
echo   Frontend: cd frontend ^&^& pnpm dev
echo.
echo Or use Docker:
echo   docker-compose -f docker-compose.dev.yml up
echo.
echo 🌟 Happy coding!