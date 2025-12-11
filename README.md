# Exam Proctoring AI - MVP

A privacy-first, AI-powered exam proctoring system with real-time monitoring and incident detection.

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Java 17+ (for local backend development)
- Python 3.11+ (for local AI development)
- Node.js 18+ (for local frontend development)

### Run Locally

```bash
chmod +x scripts/start-local.sh
./scripts/start-local.sh
```

This will start all services:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8080
- **AI Service**: http://localhost:8000
- **RabbitMQ Dashboard**: http://localhost:15672 (guest/guest)

### Manual Start

```bash
# Start infrastructure
docker-compose up postgres redis rabbitmq -d

# Backend
cd backend
./gradlew bootRun

# AI Service
cd ai-service
pip install -r requirements.txt
uvicorn app.main:app --reload

# AI Worker
python app/workers/processor.py

# Frontend
cd frontend
npm install
npm run dev
```

## 📁 Project Structure

```
Exam-Proctoring-AI/
├── backend/          # Spring Boot backend
├── ai-service/       # Python AI/CV service
├── frontend/         # React frontend
├── infra/           # Kubernetes & Terraform
├── scripts/         # Utility scripts
├── docs/            # Documentation
└── docker-compose.yml
```

## 🔑 Core Features

1. **Secure Authentication** - JWT-based auth with role management
2. **Real-time Proctoring** - Webcam monitoring with AI detection
3. **Incident Detection** - Face detection, phone detection, attention tracking
4. **Admin Dashboard** - Review incidents, mark verdicts
5. **Privacy-First** - Ephemeral video processing, minimal data retention
6. **n8n Automation** - Incident notifications and workflows

## 🧪 Testing

### Backend
```bash
cd backend
./gradlew test
```

### Frontend
```bash
cd frontend
npm test
```

### AI Service
```bash
cd ai-service
pytest tests/
```

## 🔐 Security

- All endpoints secured with JWT
- Video data encrypted in transit and at rest
- Ephemeral processing (raw video not persisted)
- 30-day data retention by default
- User consent required before webcam access

## 📊 API Endpoints

### Authentication
- `POST /api/auth/signup` - Create account
- `POST /api/auth/login` - Login
- `POST /api/auth/refresh` - Refresh token

### Exams
- `POST /api/exams/start` - Start exam session
- `POST /api/exams/stop` - End exam session

### Proctoring
- `POST /api/proctor/chunk` - Upload video chunk
- `POST /api/proctor/events` - Send proctoring events

### Admin
- `GET /api/admin/incidents` - List incidents
- `POST /api/admin/incidents/{id}/review` - Review incident

## 🎯 Default Credentials

On first run, create an admin user:

```bash
curl -X POST http://localhost:8080/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "admin123",
    "name": "Admin User",
    "role": "ADMIN"
  }'
```

## 📝 Environment Variables

### Backend
- `DATABASE_URL` - PostgreSQL connection
- `JWT_SECRET` - JWT signing key
- `RABBITMQ_HOST` - RabbitMQ host
- `REDIS_HOST` - Redis host
- `S3_BUCKET` - S3 bucket for clips

### AI Service
- `RABBITMQ_HOST` - RabbitMQ host
- `BACKEND_URL` - Backend API URL
- `REDIS_HOST` - Redis host

## 🚢 Deployment

See `docs/deployment.md` for production deployment instructions.

## 📄 License

MIT License - see LICENSE file

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📞 Support

For issues and questions, please open a GitHub issue.
