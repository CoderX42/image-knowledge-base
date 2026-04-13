# Image Knowledge Base

AI-powered image categorization and search system with semantic search, auto-tagging, and multi-source import.

## Features

- **AI Auto-Tagging**: CLIP model for image understanding and classification
- **Semantic Search**: Vector-based similarity search using Qdrant
- **Keyword Search**: Full-text search on tags, OCR text, and descriptions
- **Multiple Data Sources**: Local folders, user uploads, web crawler
- **Real-time Sync**: Watch folders for new images automatically
- **OCR Support**: Extract text from images

## Architecture

```
┌─────────────────────────────────────────────────┐
│  Frontend (React + Ant Design)                  │
└──────────────────────┬──────────────────────────┘
                       │ HTTP API
┌──────────────────────▼──────────────────────────┐
│  FastAPI Backend                             │
│  - Image Upload/Search API                   │
│  - Folder Sync                               │
│  - Crawler Scheduling                        │
└───────┬──────────────┬────────────────────────┘
        │              │
┌───────▼──────┐ ┌────▼────┐
│ AI Services  │ │ Task    │
│ CLIP/OCR/    │ │ Queue   │
│ Classifier   │ │ (Redis) │
└───────┬──────┘ └─────────┘
        │
┌───────▼────────────────┐
│ Storage                │
│ PostgreSQL + Qdrant    │
└────────────────────────┘
```

## Quick Start

### 1. Start Infrastructure

```bash
docker-compose up -d
```

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Start Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### 4. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

### Images

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/images/upload` | Upload single image |
| POST | `/api/images/upload/batch` | Batch upload |
| GET | `/api/images/` | List images |
| GET | `/api/images/{id}` | Get image details |
| DELETE | `/api/images/{id}` | Delete image |
| GET | `/api/images/by-tag/{tag}` | Get images by tag |

### Search

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/search/semantic` | Vector similarity search |
| GET | `/api/search/keyword` | Full-text search |
| GET | `/api/search/hybrid` | Combined search |
| GET | `/api/search/by-tag/{tag}` | Search by tag |

### Folders

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/folder/` | Add watched folder |
| GET | `/api/folder/` | List folders |
| POST | `/api/folder/sync` | Sync folder now |
| POST | `/api/folder/watch` | Start watching |
| DELETE | `/api/folder/{id}` | Remove folder |

### Crawler

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/crawler/start` | Start crawler |
| POST | `/api/crawler/crawl-sync` | Crawl and process |

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI + Pydantic |
| Database | PostgreSQL |
| Vector DB | Qdrant |
| Task Queue | Celery + Redis |
| CLIP Model | openai/clip-vit-base-patch32 |
| OCR | PaddleOCR |
| Classifier | google/vit-base-patch16-224 |
| Frontend | React + Ant Design |
