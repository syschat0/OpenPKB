# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

OpenPKB is an AI-enhanced personal knowledge base with a focus on **simplicity** and **elegant design**. Users create, organize, and enhance their notes through seamless LLM integration.

**Key Differentiator**: Right sidebar chat that inserts AI responses directly into documents.

## Technology Stack

- **Backend**: FastAPI + SQLite (simple, single-file deployment)
- **Frontend**: Svelte + Tailwind CSS (lightweight, clean design)
- **LLM**: OpenAI/Claude API or local Ollama
- **Database**: SQLite with FTS5 for search

## Environment Setup

### Environment Variables
백엔드 실행 전에 `backend/.env` 파일 생성:
```env
# LLM API Keys (택일)
OPENAI_API_KEY=sk-your-openai-key-here
ANTHROPIC_API_KEY=sk-ant-your-claude-key-here

# Ollama (로컬 LLM 사용시)
OLLAMA_BASE_URL=http://localhost:11434

# Database
DATABASE_PATH=./openpkb.db

# CORS (프론트엔드 주소)
FRONTEND_URL=http://localhost:5173
```

## Development Commands

### 1. 초기 환경 설정 (최초 1회)
```batch
setup_env.bat
```
- Conda 환경 `openpkb` 생성 (Python 3.11)
- 필요한 Python 패키지 설치 (FastAPI, OpenAI, Anthropic 등)
- backend, frontend 디렉토리 생성
- **⚠️ 설정 후 `backend/.env` 파일에 API 키 추가 필요**

### 2. 개발 서버 실행
```batch
# 백엔드 서버 시작 (터미널 1)
start_backend.bat
# → http://localhost:8000 (API 문서: /docs)

# 프론트엔드 서버 시작 (터미널 2)  
start_frontend.bat
# → http://localhost:5173
```

### 3. 더미 데이터 로드 (선택적)
```batch
# 백엔드 디렉토리에서
cd backend
conda activate openpkb
python test_data/load_dummy.py
```

### 4. 수동 실행 (고급 사용자)
```bash
# Conda 환경 활성화
conda activate openpkb

# 백엔드
cd backend && uvicorn main:app --reload --port 8000

# 프론트엔드 (별도 터미널)
cd frontend && npm run dev
```

## Core Features

1. **Markdown editor** with live preview
2. **AI chat sidebar** with insert-to-document functionality ⭐
3. **Auto-categorization** and smart tagging via LLM
4. **Tree-view navigation** for document organization
5. **Full-text search** with semantic understanding

## UI Design Principles

**Clean & Minimal** (GitHub/Open-WebUI inspired)
- 3-panel layout: Tree navigation | Editor | AI chat
- Generous whitespace and subtle colors
- Dark/light theme toggle
- System fonts for readability

## Project Structure

```
OpenPKB/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── database.py          # SQLite setup
│   ├── llm_service.py       # AI integration
│   ├── init_db.py          # Database initialization
│   ├── requirements.txt
│   ├── .env.example        # Environment variables template
│   └── test_data/          # API 테스트용 더미 데이터
│       ├── documents.json   # 샘플 문서 데이터
│       ├── load_dummy.py    # 더미 데이터 로드 스크립트
│       └── markdown_samples/ # 마크다운 샘플 파일들
├── frontend/
│   ├── src/
│   │   ├── App.svelte
│   │   └── components/
│   │       ├── DocumentTree.svelte
│   │       ├── MarkdownEditor.svelte
│   │       └── ChatSidebar.svelte
│   └── package.json
└── CLAUDE.md
```

## Database Schema

```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT,
    folder_path TEXT,
    tags TEXT, -- JSON array
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE VIRTUAL TABLE documents_fts USING fts5(
    title, content, tags,
    content='documents'
);
```

## API Endpoints

```python
# Documents
GET    /api/documents              # List all documents (with folder_path)
POST   /api/documents              # Create new document (with folder_path)
GET    /api/documents/{id}         # Get document by ID
PUT    /api/documents/{id}         # Update document (including folder_path)
DELETE /api/documents/{id}         # Delete document

# Folder Structure (derived from documents)
GET    /api/folders                # Get folder tree from document folder_paths
GET    /api/documents?folder={path} # Get documents in specific folder

# AI Features ⭐
POST   /api/llm/chat               # Chat with AI
POST   /api/llm/categorize         # Auto-categorize document (returns folder_path)
POST   /api/llm/tag               # Generate tags for document

# Search
GET    /api/search?q={query}       # Full-text search
GET    /api/search?folder={path}   # Search within specific folder
```

## Development Priority

1. Basic CRUD + SQLite setup
2. Markdown editor with folder structure
3. **AI chat sidebar integration** ⭐ (core feature)
4. Auto-categorization and tagging
5. Search and UI polish

## Design Guidelines

- **Simplicity first**: Avoid feature bloat
- **Clean typography**: Focus on readability
- **Minimal UI**: Let content be the focus
- **Consistent spacing**: Use Tailwind's spacing scale
- **Subtle interactions**: Smooth, non-distracting animations