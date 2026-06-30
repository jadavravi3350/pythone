# CodeShare

A complete production-ready real-time collaborative code editor application.

## Tech Stack

- **Frontend**: Next.js 15, TypeScript, Tailwind CSS, Monaco Editor, Zustand, Socket.IO Client.
- **Backend**: FastAPI, SQLAlchemy, PostgreSQL, Socket.IO, JWT Auth, Alembic.

## Prerequisites

- Docker and Docker Compose
- (Optional) Node.js 20+ and Python 3.11+ for local development without Docker.

## Setup Instructions

### 1. Using Docker (Recommended for Production)

The easiest way to run the entire stack (PostgreSQL, FastAPI Backend, Next.js Frontend) is via Docker Compose.

1. Clone the repository and navigate to the root directory.
2. Build and start the services:

```bash
docker-compose up --build
```

- **Frontend** will be available at: http://localhost:3000
- **Backend API** will be available at: http://localhost:8000
- **Database** will run on port 5432.

Alembic migrations will automatically run and provision the database tables when the backend container starts.

### 2. Local Development (Without Docker)

#### Backend Setup

1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Set up the environment variables (a `.env` file is provided). By default, it will fall back to SQLite (`codeshare.db`) if no PostgreSQL is running.
4. Run the development server:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

#### Frontend Setup

1. Navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Next.js development server:
   ```bash
   npm run dev
   ```

## Features

- **Authentication**: JWT-based login and registration.
- **Real-time Collaboration**: Code changes and cursor movements are synchronized instantly via WebSockets (Socket.IO).
- **Multi-language Support**: JavaScript, Python, TypeScript, Java, C++, and PHP.
- **Room Management**: Create rooms, join via ID, and chat with members.
- **Modern UI**: Built with Tailwind CSS featuring a sleek, responsive, glassmorphism dark theme.
