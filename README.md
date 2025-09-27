# Report Tracker

A full-stack web application for tracking and managing event reports with admin and user roles. The system generates reports by fetching data from SpotHero API and Excel files, then allows admins to assign reports to different teams.

## 🏗️ Architecture

- **Frontend**: React.js with modern UI components
- **Backend**: Flask (Python) with JWT authentication
- **Database**: PostgreSQL
- **Containerization**: Docker & Docker Compose
- **External APIs**: SpotHero API for event data

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js (for frontend development)
- Python 3.8+ (for backend development)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd report_tracker
```

### 2. Start the Application

```bash
# Start all services (database, backend, frontend)
docker-compose up --build
```

This will:
- Start PostgreSQL database on port 5432
- Start Flask backend on port 5000

Then you can run the frontend:
```bash
cd frontend
npm start
```

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **Database**: localhost:5432

## 🔐 Default Credentials

### Admin Account
- **Username**: `admin`
- **Password**: `adminpass`

### User Registration
- Regular users can register through the frontend
- Admins can create users through the admin panel

## 📁 Project Structure

```
report_tracker/
├── backend/                 # Flask backend
│   ├── app.py              # Main Flask application
│   ├── auth.py             # Authentication logic
│   ├── adminApi.py         # Admin-only endpoints
│   ├── userApi.py          # User endpoints
│   ├── db.py               # Database utilities
│   ├── utils.py            # Helper functions
│   ├── get_smallEventsReport.py  # Report generation
│   ├── requirements.txt    # Python dependencies
│   ├── schema.sql          # Database schema
│   ├── Dockerfile          # Backend container config
│   └── data/               # Excel data files
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # Reusable components
│   │   ├── pages/          # Page components
│   │   ├── api.js          # API client
│   │   └── App.jsx         # Main app component
│   ├── package.json        # Node.js dependencies
│   └── public/             # Static assets
├── docker-compose.yml      # Multi-container setup
└── README.md              # This file
```



## 🐳 Docker Commands

```bash
# Start all services
docker-compose up

# Start in background
docker-compose up -d

# Rebuild and start
docker-compose up --build

# Stop all services
docker-compose down

# View logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend
docker-compose logs db
```

