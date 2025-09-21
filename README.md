# Yoronaur (न्यायसाथी) - Justice Companion

> **Democratizing Legal Justice for India's 1.4 Billion Citizens**

Yoronaur is a revolutionary AI-powered legal document analysis platform that helps Indian citizens understand legal documents, assess risks, and make informed decisions. Built with cutting-edge technology including Google Cloud AI, Next.js 14, and FastAPI.

## 🚀 Features

- **AI-Powered Document Analysis**: Advanced risk assessment using Google Cloud Vertex AI
- **Multilingual Support**: Support for 10+ Indian languages including Hindi, Tamil, Bengali, and more
- **Voice Interface**: Voice input/output capabilities for accessibility
- **Real-time Q&A**: Interactive chat interface for document-related queries
- **Risk Visualization**: Comprehensive dashboards with risk breakdowns and recommendations
- **Secure & Private**: End-to-end encryption and GDPR/DPDP compliance

## 🏗️ Architecture

This is a monorepo containing:

- **Frontend**: Next.js 14 with TypeScript, Tailwind CSS, and shadcn/ui
- **Backend**: FastAPI with Python 3.11+, PostgreSQL, and Redis
- **Shared**: Common types and utilities
- **AI Integration**: Google Cloud Vertex AI, Document AI, and Translation API

## 🛠️ Tech Stack

### Frontend
- Next.js 14 with App Router
- TypeScript
- Tailwind CSS
- shadcn/ui components
- Framer Motion
- React Hook Form + Zod

### Backend
- FastAPI (Python 3.11+)
- PostgreSQL with SQLAlchemy 2.0
- Redis for caching
- Google Cloud AI services
- JWT authentication

### Infrastructure
- Docker & Docker Compose
- Google Cloud Run
- Cloud SQL (PostgreSQL)
- Cloud Storage
- Terraform for IaC

# Yoronaur (न्यायसाथी) - Justice Companion

> **Democratizing Legal Justice for India's 1.4 Billion Citizens**

Yoronaur is a revolutionary AI-powered legal document analysis platform that helps Indian citizens understand legal documents, assess risks, and make informed decisions. Built with cutting-edge technology including Google Cloud AI, Next.js 14, and FastAPI.

## 🚀 Features

- **AI-Powered Document Analysis**: Advanced risk assessment using Google Cloud Vertex AI
- **Multilingual Support**: Support for 10+ Indian languages including Hindi, Tamil, Bengali, and more
- **Voice Interface**: Voice input/output capabilities for accessibility
- **Real-time Q&A**: Interactive chat interface for document-related queries
- **Risk Visualization**: Comprehensive dashboards with risk breakdowns and recommendations
- **Secure & Private**: End-to-end encryption and GDPR/DPDP compliance

## 🏗️ Architecture

This is a monorepo containing:

- **Frontend**: Next.js 14 with TypeScript, Tailwind CSS, and shadcn/ui
- **Backend**: FastAPI with Python 3.11+, PostgreSQL, and Redis
- **Shared**: Common types and utilities
- **AI Integration**: Google Cloud Vertex AI, Document AI, and Translation API

## �️ Tech Stack

### Frontend
- Next.js 14 with App Router
- TypeScript
- Tailwind CSS
- shadcn/ui components
- Framer Motion
- React Hook Form + Zod
- React Query for data fetching

### Backend
- FastAPI (Python 3.11+)
- PostgreSQL with SQLAlchemy 2.0
- Redis for caching
- Google Cloud AI services
- JWT authentication
- Structured logging with structlog

### Infrastructure
- Docker & Docker Compose
- Google Cloud Run
- Cloud SQL (PostgreSQL)
- Cloud Storage
- Terraform for IaC

## �🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- pnpm 8+
- Docker (optional but recommended)

### Option 1: Automated Setup (Recommended)

**For Windows:**
```cmd
scripts\setup-dev.bat
```

**For macOS/Linux:**
```bash
chmod +x scripts/setup-dev.sh
./scripts/setup-dev.sh
```

### Option 2: Manual Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/yoronaur.git
   cd yoronaur
   ```

2. **Install dependencies**
   ```bash
   pnpm install
   ```

3. **Set up environment variables**
   ```bash
   # Backend
   cp backend/.env.example backend/.env
   
   # Frontend
   cp frontend/.env.example frontend/.env.local
   
   # Edit the files with your configuration
   ```

4. **Start infrastructure services**
   ```bash
   docker-compose -f docker-compose.dev.yml up -d postgres redis
   ```

5. **Start development servers**
   ```bash
   # Terminal 1: Backend
   cd backend
   uvicorn app.main:app --reload
   
   # Terminal 2: Frontend
   cd frontend
   pnpm dev
   ```

   This will start:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/api/docs

### Using Docker (Full Stack)

```bash
# Start all services
docker-compose -f docker-compose.dev.yml up

# Or in detached mode
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose -f docker-compose.dev.yml logs -f

# Stop services
docker-compose -f docker-compose.dev.yml down
```

## 📦 Available Scripts

- `pnpm dev` - Start development servers
- `pnpm build` - Build all applications
- `pnpm test` - Run all tests
- `pnpm test:e2e` - Run end-to-end tests
- `pnpm lint` - Lint all code
- `pnpm type-check` - Type check all TypeScript
- `pnpm deploy:staging` - Deploy to staging
- `pnpm deploy:prod` - Deploy to production

## 🌍 Environment Variables

### Backend (.env)
```env
# Environment
ENVIRONMENT=development
DEBUG=true

# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/yoronaur

# Redis
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=your-super-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Google Cloud
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json
VERTEX_AI_PROJECT=your-project-id
VERTEX_AI_LOCATION=us-central1

# Google OAuth
GOOGLE_OAUTH_CLIENT_ID=your-client-id
GOOGLE_OAUTH_CLIENT_SECRET=your-client-secret
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_URL=http://localhost:3000
NEXT_PUBLIC_GOOGLE_CLIENT_ID=your-google-client-id
```

## 🔧 Development Workflow

### Backend Development

1. **Database Migrations**
   ```bash
   cd backend
   python -c "
   import asyncio
   from app.core.database import init_db
   asyncio.run(init_db())
   "
   ```

2. **Add New Dependencies**
   ```bash
   cd backend
   pip install new-package
   pip freeze > requirements.txt
   ```

3. **Run Tests**
   ```bash
   cd backend
   pytest
   ```

### Frontend Development

1. **Add New Dependencies**
   ```bash
   cd frontend
   pnpm add new-package
   ```

2. **Add UI Components**
   ```bash
   cd frontend
   npx shadcn-ui@latest add button
   ```

3. **Run Tests**
   ```bash
   cd frontend
   pnpm test
   ```

## 🗂️ Project Structure

```
yoronaur/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Core functionality
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   └── main.py         # App entry point
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile         # Backend Docker config
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/           # Next.js 14 app router
│   │   ├── components/    # React components
│   │   ├── lib/           # Utilities and hooks
│   │   └── types/         # TypeScript types
│   ├── package.json       # Node dependencies
│   └── Dockerfile         # Frontend Docker config
├── shared/                 # Shared types and utilities
│   ├── src/
│   │   ├── types/         # Common TypeScript types
│   │   └── utils/         # Shared utilities
│   └── package.json
├── scripts/               # Development scripts
├── docker-compose.dev.yml # Development Docker setup
└── package.json          # Root package.json
```

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest --cov=app tests/
```

### Frontend Tests
```bash
cd frontend
pnpm test
pnpm test:e2e
```

### API Testing
- Interactive API docs: http://localhost:8000/api/docs
- ReDoc documentation: http://localhost:8000/api/redoc

## 📊 Success Metrics

We aim to achieve:
- **User Engagement**: 50,000+ monthly active users
- **Document Processing**: 250,000+ documents analyzed
- **Accuracy Rate**: 85%+ correct risk assessments
- **User Satisfaction**: 4.5+ rating on app stores
- **Legal Impact**: 10,000+ prevented disputes
- **Cost Savings**: ₹25 crore in prevented litigation costs

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Workflow

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Errors**
   ```bash
   # Restart PostgreSQL container
   docker-compose -f docker-compose.dev.yml restart postgres
   ```

2. **Port Already in Use**
   ```bash
   # Kill processes on ports 3000, 8000
   npx kill-port 3000 8000
   ```

3. **Permission Errors**
   ```bash
   # Make scripts executable
   chmod +x scripts/*.sh
   ```

4. **Docker Issues**
   ```bash
   # Clean up Docker
   docker system prune -a
   docker-compose -f docker-compose.dev.yml down --volumes
   ```

### Getting Help

- Check the [Issues](https://github.com/yourusername/yoronaur/issues) page
- Join our community discussions
- Email: support@yoronaur.com

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built for India's 1.4 billion citizens
- Inspired by the vision of accessible justice
- Powered by Google Cloud AI and modern web technologies

## 📞 Support

For support, email support@yoronaur.com or join our community discussions.

---

**Made with ❤️ for Justice in India**

## 📦 Available Scripts

- `pnpm dev` - Start development servers
- `pnpm build` - Build all applications
- `pnpm test` - Run all tests
- `pnpm test:e2e` - Run end-to-end tests
- `pnpm lint` - Lint all code
- `pnpm type-check` - Type check all TypeScript
- `pnpm deploy:staging` - Deploy to staging
- `pnpm deploy:prod` - Deploy to production

## 🌍 Environment Variables

### Core Configuration
```env
# Google Cloud
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json

# Database
DATABASE_URL=postgresql://user:pass@host:5432/yoronaur
REDIS_URL=redis://localhost:6379/0

# Authentication
JWT_SECRET_KEY=your-secret-key
GOOGLE_OAUTH_CLIENT_ID=your-client-id

# AI Services
VERTEX_AI_PROJECT=your-project-id
VERTEX_AI_LOCATION=us-central1
```

## 📊 Success Metrics

We aim to achieve:
- **User Engagement**: 50,000+ monthly active users
- **Document Processing**: 250,000+ documents analyzed
- **Accuracy Rate**: 85%+ correct risk assessments
- **User Satisfaction**: 4.5+ rating on app stores
- **Legal Impact**: 10,000+ prevented disputes
- **Cost Savings**: ₹25 crore in prevented litigation costs

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Workflow

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built for India's 1.4 billion citizens
- Inspired by the vision of accessible justice
- Powered by Google Cloud AI and modern web technologies

## 📞 Support

For support, email support@yoronaur.com or join our community discussions.

---

**Made with ❤️ for Justice in India**
