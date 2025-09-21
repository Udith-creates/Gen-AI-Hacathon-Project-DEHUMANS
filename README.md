# 🏛️ Yoronaur (न्यायसाथी) - AI-Powered Legal Document Analysis Platform

<div align="center">

![Yoronaur Banner](https://img.shields.io/badge/Yoronaur-Legal%20AI%20Platform-FF6B35?style=for-the-badge&logo=scales&logoColor=white)

[![Next.js](https://img.shields.io/badge/Next.js-14-black?style=flat&logo=next.js&logoColor=white)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Google Cloud](https://img.shields.io/badge/Google%20Cloud-AI%20Powered-4285F4?style=flat&logo=google-cloud&logoColor=white)](https://cloud.google.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-3178C6?style=flat&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?style=flat&logo=postgresql&logoColor=white)](https://postgresql.org/)

**Democratizing Legal Justice for India's 1.4 Billion Citizens** 🇮🇳

*Revolutionary AI-powered platform that makes legal documents understandable for every Indian citizen*

[🚀 Live Demo](#) • [📖 Documentation](./docs) • [🎥 Video Demo](#) • [🐛 Report Bug](https://github.com/Udith-creates/Gen-AI-Hacathon-Project-DEHUMANS/issues)

</div>

---

## 🌟 What is Yoronaur?

**Yoronaur** (meaning "Justice Companion" in Sanskrit) is a revolutionary AI-powered legal document analysis platform specifically designed for the Indian legal ecosystem. It transforms complex legal documents into plain, understandable language while providing comprehensive risk assessments and actionable insights.

### 🎯 The Problem We Solve
- **70% of Indians** cannot understand legal documents due to complex language
- **Legal consultation** costs ₹500-₹5000+ per hour, making it inaccessible
- **Language barriers** prevent access to legal services in regional languages
- **Legal illiteracy** leads to poor decision-making and exploitation

### 💡 Our Solution
Yoronaur democratizes legal access by providing:
- 🤖 **AI-powered document analysis** in plain language
- 🎯 **Risk assessment** with actionable recommendations  
- 🌏 **12 Indian languages** support with cultural context
- 💬 **Interactive legal assistant** for instant queries
- 🔒 **Secure platform** with enterprise-grade security

---

## ✨ Key Features

### 🔍 AI-Powered Document Analysis
- **Smart Risk Assessment**: Comprehensive analysis with Low/Medium/High/Critical risk scoring
- **Clause Identification**: Automatic detection and explanation of key legal clauses
- **Plain Language Summaries**: Convert complex legal jargon into understandable language
- **Document Intelligence**: Support for PDF, DOC, DOCX, TXT files (up to 10MB)
- **Confidence Scoring**: AI confidence levels for each analysis component

### 💬 Interactive Legal Assistant
- **Real-time Q&A**: Ask questions about your documents and get instant AI responses
- **Context-Aware**: AI understands your document content and provides relevant insights
- **Voice Interface**: Support for voice queries and audio responses (accessibility focused)
- **Chat History**: Persistent conversation history for each document
- **Suggested Questions**: Pre-built questions for common legal scenarios

### 🌏 Comprehensive Multilingual Support
- **12 Indian Languages**: Hindi (हिंदी), Tamil (தமிழ்), Telugu (తెలుగు), Bengali (বাংলা), Gujarati (ગુજરાતી), Kannada (ಕನ್ನಡ), Malayalam (മലയാളം), Marathi (मराठी), Punjabi (ਪੰਜਾਬੀ), Odia (ଓଡ଼ିଆ), Assamese (অসমীয়া), English
- **Real-time Translation**: Instant translation of analysis results and chat responses
- **Cultural Context**: Legal analysis adapted for Indian legal framework and regional practices
- **Language Auto-Detection**: Automatically detect document language with confidence scoring

### 🔐 Enterprise-Grade Security
- **JWT Authentication**: Secure token-based authentication with refresh token rotation
- **Google OAuth Integration**: Single sign-on with Google accounts for seamless access
- **Data Encryption**: End-to-end encryption for sensitive legal documents
- **Role-Based Access**: User and admin role management with granular permissions
- **Audit Logging**: Complete audit trail of all document activities and user actions
- **GDPR/DPDP Compliance**: Full compliance with data protection regulations

### 📊 Advanced Analytics & Insights
- **Risk Visualization**: Interactive charts, graphs, and dashboards for risk assessment
- **Document Intelligence**: Analytics on document patterns, clause types, and risk factors
- **Usage Statistics**: Track your document analysis history with trend analysis
- **Comparative Analysis**: Compare risks across multiple documents and time periods
- **Performance Metrics**: Monitor AI analysis accuracy and confidence scores

### 🏢 Professional Document Management
- **Smart Organization**: Automatic categorization of document types (contracts, agreements, policies)
- **Advanced Search**: Multi-criteria search with full-text search capabilities
- **Batch Processing**: Upload and analyze multiple documents simultaneously
- **Export Options**: Download analysis results in PDF, Word, or JSON formats
- **Cloud Storage**: Secure cloud storage with Google Cloud Platform integration
- **Version Control**: Track document versions and analysis history

---

## 🏗️ Technical Architecture

### 🎨 Frontend (Next.js 14)
```
frontend/
├── src/
│   ├── app/                 # Next.js App Router pages
│   ├── components/          # Reusable UI components
│   │   ├── dashboard/       # Dashboard-specific components
│   │   └── ui/             # shadcn/ui components
│   ├── contexts/           # React contexts (auth, language)
│   ├── lib/                # Utilities and API client
│   └── types/              # TypeScript type definitions
├── public/                 # Static assets
└── tailwind.config.js      # Tailwind CSS configuration
```

**Technologies:**
- **Next.js 14** with App Router for modern React development
- **TypeScript** for type safety and better developer experience
- **Tailwind CSS** with custom Indian theme colors (Saffron & Green)
- **shadcn/ui** for consistent, accessible UI components
- **React Query** for efficient data fetching and caching
- **Framer Motion** for smooth animations and transitions

### ⚙️ Backend (FastAPI)
```
backend/
├── app/
│   ├── api/v1/endpoints/    # REST API endpoints
│   ├── core/               # Configuration and dependencies
│   ├── models/             # SQLAlchemy database models
│   ├── services/           # Business logic and AI services
│   └── main.py            # FastAPI application entry point
├── alembic/               # Database migrations
└── requirements.txt       # Python dependencies
```

**Technologies:**
- **FastAPI** for high-performance async API development
- **PostgreSQL** with SQLAlchemy 2.0 ORM for robust data storage
- **Redis** for caching and session management
- **JWT** authentication with refresh token rotation
- **Structured Logging** with Python structlog
- **Pydantic** for data validation and serialization

### 🤖 AI & Cloud Services
```
AI Pipeline:
Document Upload → Text Extraction → Risk Analysis → Translation → Results
      ↓              ↓               ↓              ↓          ↓
 Cloud Storage → Document AI → Vertex AI → Translation → Frontend
```

**Google Cloud Services:**
- **Vertex AI** - Custom legal analysis models and risk assessment
- **Document AI** - Text extraction from PDFs and scanned documents
- **Translation API** - Real-time translation for 12 Indian languages
- **Cloud Storage** - Secure document storage with encryption
- **Cloud SQL** - Managed PostgreSQL database
- **Cloud Run** - Serverless container deployment

### 🛠️ Development & DevOps
- **Docker & Docker Compose** for containerized development
- **Alembic** for database schema migrations
- **Poetry/pip** for Python dependency management
- **ESLint & Prettier** for code formatting and linting
- **GitHub Actions** ready for CI/CD pipeline
- **Environment-based** configuration management

---

## 🚀 Quick Start

### Prerequisites
- **Node.js** 18+ and npm/yarn
- **Python** 3.11+ and pip
- **Docker** and Docker Compose
- **PostgreSQL** 15+
- **Redis** 6+
- **Google Cloud** account with billing enabled

### 1. Clone the Repository
```bash
git clone https://github.com/Udith-creates/Gen-AI-Hacathon-Project-DEHUMANS.git
cd Gen-AI-Hacathon-Project-DEHUMANS
```

### 2. Environment Setup
```bash
# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local

# Edit the .env files with your API keys (see API Keys section below)
```

### 3. Google Cloud Setup
1. Create a Google Cloud Project
2. Enable required APIs:
   ```bash
   gcloud services enable aiplatform.googleapis.com
   gcloud services enable documentai.googleapis.com
   gcloud services enable translate.googleapis.com
   gcloud services enable storage.googleapis.com
   ```
3. Create service account and download JSON key
4. Create Cloud Storage bucket for document storage

### 4. Database Setup
```bash
# Start PostgreSQL and Redis with Docker
docker-compose up -d postgres redis

# Run database migrations
cd backend
python -m alembic upgrade head
```

### 5. Start Development Servers
```bash
# Terminal 1: Backend
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Frontend
cd frontend
npm install
npm run dev
```

### 6. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

---

## 🔑 Required API Keys

### Essential Services
1. **Google Cloud Project ID** - Core AI services
2. **Google Cloud Service Account JSON** - Authentication
3. **Google OAuth Client ID & Secret** - User authentication
4. **Document AI Processor ID** - Text extraction

### Configuration Guide
```bash
# Backend (.env)
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
GOOGLE_OAUTH_CLIENT_ID=your-oauth-client-id
GOOGLE_OAUTH_CLIENT_SECRET=your-oauth-client-secret
DOCUMENT_AI_PROCESSOR_ID=your-processor-id
SECRET_KEY=your-super-secret-jwt-key

# Frontend (.env.local)
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_GOOGLE_CLIENT_ID=your-oauth-client-id
```

### Free Tier Limits
- **Vertex AI**: 20 requests/minute
- **Document AI**: 1,000 pages/month
- **Translation API**: 500,000 characters/month
- **Cloud Storage**: 5GB free

---

## 📊 Project Structure

```
yoronaur/
├── 📁 backend/                 # FastAPI backend application
│   ├── 📁 app/
│   │   ├── 📁 api/v1/endpoints/ # REST API endpoints
│   │   ├── 📁 core/            # Configuration, dependencies
│   │   ├── 📁 models/          # Database models
│   │   ├── 📁 services/        # Business logic, AI services
│   │   └── 📄 main.py          # FastAPI app entry point
│   ├── 📁 alembic/             # Database migrations
│   ├── 📄 requirements.txt     # Python dependencies
│   └── 📄 .env.example         # Environment template
├── 📁 frontend/                # Next.js frontend application
│   ├── 📁 src/
│   │   ├── 📁 app/             # Next.js App Router
│   │   ├── 📁 components/      # React components
│   │   ├── 📁 contexts/        # React contexts
│   │   ├── 📁 lib/             # Utilities, API client
│   │   └── 📁 types/           # TypeScript types
│   ├── 📄 package.json         # Node.js dependencies
│   └── 📄 .env.example         # Environment template
├── 📁 shared/                  # Shared types and utilities
├── 📁 docs/                    # Documentation
├── 📄 docker-compose.yml       # Docker services
├── 📄 README.md               # This file
└── 📄 IMPLEMENTATION_SUMMARY.md # Detailed implementation guide
```

---

## 🤝 Contributing

We welcome contributions to make Yoronaur better! Here's how you can help:

### Development Process
1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Areas for Contribution
- 🌐 **Language Support**: Add more Indian languages
- 🤖 **AI Models**: Improve legal analysis accuracy
- 🎨 **UI/UX**: Enhance user interface and experience
- 📚 **Documentation**: Improve guides and tutorials
- 🧪 **Testing**: Add comprehensive test coverage
- 🔒 **Security**: Enhance security features

### Code Style
- **Frontend**: ESLint + Prettier configuration
- **Backend**: Black + isort for Python formatting
- **Commits**: Follow conventional commit messages
- **Documentation**: Update docs for any new features

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 👥 Team

**Developed by Team DEHUMANS for the Gen AI Hackathon**

- **Lead Developer**: [@Udith-creates](https://github.com/Udith-creates)
- **AI/ML Engineer**: [Team Member]
- **Frontend Developer**: [Team Member]
- **Backend Developer**: [Team Member]

---

## 🙏 Acknowledgments

- **Google Cloud AI** for providing powerful AI services
- **Next.js & FastAPI** teams for excellent frameworks
- **Indian Legal System** experts for domain knowledge
- **Open Source Community** for amazing tools and libraries

---

## 📞 Support

### Get Help
- 📧 **Email**: support@yoronaur.com
- 💬 **Discord**: [Join our community](#)
- 🐛 **Issues**: [GitHub Issues](https://github.com/Udith-creates/Gen-AI-Hacathon-Project-DEHUMANS/issues)
- 📖 **Documentation**: [Full Docs](./docs)

### Quick Links
- [🚀 Deployment Guide](./docs/deployment.md)
- [🔧 API Reference](./docs/api.md)
- [🤖 AI Models Guide](./docs/ai-models.md)
- [🌐 Translation Guide](./docs/translation.md)
- [🔒 Security Best Practices](./docs/security.md)

---

<div align="center">

**Made with ❤️ for India's Legal Empowerment**

*Yoronaur - Making Legal Justice Accessible to All* 🇮🇳

⭐ **Star this repo if you found it helpful!** ⭐

</div>