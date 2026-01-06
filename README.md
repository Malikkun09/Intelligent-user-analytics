# Intelligent User Behavior Analytics API

REST API + Machine Learning untuk menganalisis perilaku user, klasifikasi risiko, dan prediksi aktivitas.

## Fitur Utama

- **JWT Authentication** - Secure login/register dengan JSON Web Tokens
- **RBAC (Role-Based Access Control)** - Tiga peran: Admin, Analyst, User
- **Activity Tracking** - Simpan dan analisis aktivitas user
- **Machine Learning Pipeline** - Training model dan prediksi risiko
- **SQLite Database** - Lightweight database untuk development

## Tech Stack

| Komponen | Technology |
|----------|------------|
| Framework | FastAPI |
| Database | SQLite + SQLAlchemy |
| Auth | JWT (python-jose) |
| ML | Scikit-learn |
| Password | Bcrypt |
| API Docs | Swagger UI |

## Struktur Proyek

```
intelligent-user-analytics/
├── backend/
│   ├── app/
│   │   ├── core/           # Config, security, JWT, role checker
│   │   ├── database/       # DB connection, session, seed
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── repositories/   # Data access layer
│   │   ├── services/       # Business logic
│   │   ├── api/routes/     # API endpoints
│   │   ├── ml/             # ML pipeline
│   │   │   ├── datasets/
│   │   │   ├── preprocessing/
│   │   │   ├── training/
│   │   │   └── inference/
│   │   └── utils/
│   ├── tests/
│   └── requirements.txt
├── docs/
└── README.md
```

## Instalasi

```bash
# Clone/cloning project
cd intelligent-user-analytics

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env sesuai kebutuhan

# Initialize database
cd backend
python -m app.database.seed

# Start server
uvicorn app.main:app --reload
```

Server berjalan di `http://localhost:8000`

## Default Users (after seed)

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Admin |
| analyst | analyst123 | Analyst |
| user1 | user123 | User |

## API Endpoints

### Authentication

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/auth/register` | Register user | No |
| POST | `/api/v1/auth/login` | Login, get JWT | No |

### Users

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/users/me` | Get current user | Required |
| GET | `/api/v1/users/` | List all users | Admin |
| GET | `/api/v1/users/{id}` | Get user by ID | Required |
| PUT | `/api/v1/users/{id}` | Update user | Admin |

### Activities

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/activities/` | Create activity | Required |
| GET | `/api/v1/activities/` | List all activities | Analyst/Admin |
| GET | `/api/v1/activities/user/{id}` | User's activities | Required |

### Machine Learning

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/ml/train` | Train ML model | Required |
| POST | `/api/v1/ml/predict` | Predict risk level | Required |
| GET | `/api/v1/ml/predictions` | Get prediction history | Required |
| GET | `/api/v1/ml/predictions/latest` | Latest prediction | Required |

## Contoh Request

### 1. Register

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpass123","email":"test@example.com"}'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "role": "admin"
  }
}
```

### 3. Create Activity

```bash
curl -X POST http://localhost:8000/api/v1/activities/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "activity_type": "page_view",
    "session_duration": 300,
    "page_views": 10,
    "click_rate": 0.6
  }'
```

### 4. Train Model

```bash
curl -X POST http://localhost:8000/api/v1/ml/train \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 5. Predict Risk

```bash
curl -X POST http://localhost:8000/api/v1/ml/predict \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "session_duration": 600,
    "page_views": 20,
    "login_frequency": 5,
    "click_rate": 0.7
  }'
```

Response:
```json
{
  "id": 1,
  "user_id": 1,
  "prediction_type": "risk_level",
  "prediction_value": "medium",
  "confidence_score": 0.85,
  "model_version": "1.0.0",
  "created_at": "2024-01-15T10:30:00"
}
```

## ML Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    ML Pipeline Flow                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  1. DATA COLLECTION                                         │
│     └── User activity data (session, page views, etc.)      │
│                          ↓                                   │
│  2. PREPROCESSING                                           │
│     └── Feature engineering, normalization                  │
│                          ↓                                   │
│  3. TRAINING                                                │
│     └── Random Forest classifier                            │
│                          ↓                                   │
│  4. PERSISTENCE                                             │
│     └── Save model to .pkl file                             │
│                          ↓                                   │
│  5. INFERENCE                                               │
│     └── Real-time prediction via API                        │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Model Features

| Feature | Description | Range |
|---------|-------------|-------|
| session_duration | Duration of user session (seconds) | 0 - ∞ |
| page_views | Number of pages viewed | 0 - ∞ |
| login_frequency | Logins per day | 0 - ∞ |
| click_rate | Click ratio (0-1) | 0 - 1 |

### Risk Levels

- **low**: Normal user behavior
- **medium**: Suspicious patterns detected
- **high**: High-risk activity, requires attention

## Roles & Permissions

| Role | Permissions |
|------|-------------|
| Admin | Full access (all endpoints) |
| Analyst | View activities, users, ML predictions |
| User | Own data, create activities, get predictions |

## Development

```bash
# Run with hot reload
uvicorn app.main:app --reload --port 8000

# Run tests
pytest backend/tests/ -v

# Train ML model manually
python backend/app/ml/training/train_model.py
```

## API Documentation

Setelah server berjalan:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Lisensi

MIT License
