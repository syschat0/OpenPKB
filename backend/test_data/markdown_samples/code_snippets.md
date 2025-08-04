# 코드 스니펫 모음

개발 중 자주 사용하는 코드 조각들을 모아둔 노트입니다.

## Python

### FastAPI 기본 구조

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="OpenPKB API")

class DocumentCreate(BaseModel):
    title: str
    content: str
    folder_path: str = ""
    tags: list[str] = []

@app.get("/")
async def root():
    return {"message": "OpenPKB API Server"}

@app.post("/api/documents")
async def create_document(document: DocumentCreate):
    # 문서 생성 로직
    return {"id": 1, **document.dict()}
```

### SQLite 연결

```python
import sqlite3
import json

def get_db_connection():
    conn = sqlite3.connect('openpkb.db')
    conn.row_factory = sqlite3.Row
    return conn

def create_document(title, content, folder_path, tags):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO documents (title, content, folder_path, tags)
        VALUES (?, ?, ?, ?)
    """, (title, content, folder_path, json.dumps(tags)))
    
    conn.commit()
    document_id = cursor.lastrowid
    conn.close()
    
    return document_id
```

## JavaScript/Svelte

### API 호출 함수

```javascript
// API 클라이언트
class OpenPKBAPI {
    constructor(baseURL = 'http://localhost:8000') {
        this.baseURL = baseURL;
    }

    async getDocuments() {
        const response = await fetch(`${this.baseURL}/api/documents`);
        return response.json();
    }

    async createDocument(document) {
        const response = await fetch(`${this.baseURL}/api/documents`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(document)
        });
        return response.json();
    }

    async chatWithAI(message) {
        const response = await fetch(`${this.baseURL}/api/llm/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message })
        });
        return response.json();
    }
}
```

### Svelte Store

```javascript
// stores/documents.js
import { writable } from 'svelte/store';

export const documents = writable([]);
export const currentDocument = writable(null);
export const folderTree = writable({});

export const documentStore = {
    subscribe: documents.subscribe,
    
    async loadAll() {
        const api = new OpenPKBAPI();
        const docs = await api.getDocuments();
        documents.set(docs);
    },
    
    async create(document) {
        const api = new OpenPKBAPI();
        const newDoc = await api.createDocument(document);
        documents.update(docs => [...docs, newDoc]);
        return newDoc;
    }
};
```

## CSS/Tailwind

### 레이아웃 클래스

```css
/* 3-panel 레이아웃 */
.app-layout {
    @apply h-screen flex;
}

.sidebar {
    @apply w-64 bg-gray-50 border-r border-gray-200 overflow-y-auto;
}

.main-content {
    @apply flex-1 flex flex-col;
}

.editor-pane {
    @apply flex-1 p-4;
}

.chat-sidebar {
    @apply w-80 bg-white border-l border-gray-200 flex flex-col;
}

/* 다크 모드 */
@media (prefers-color-scheme: dark) {
    .sidebar {
        @apply bg-gray-900 border-gray-700;
    }
    
    .chat-sidebar {
        @apply bg-gray-800 border-gray-700;
    }
}
```

## SQL 쿼리

### 전문 검색

```sql
-- FTS5를 사용한 전문 검색
SELECT d.*, 
       snippet(documents_fts, 1, '<mark>', '</mark>', '...', 32) as snippet
FROM documents d
JOIN documents_fts ON documents_fts.rowid = d.id
WHERE documents_fts MATCH ?
ORDER BY rank;

-- 폴더별 문서 수
SELECT folder_path, COUNT(*) as count
FROM documents
WHERE folder_path IS NOT NULL
GROUP BY folder_path
ORDER BY folder_path;

-- 태그별 문서 검색 (JSON 함수 사용)
SELECT *
FROM documents
WHERE JSON_EXTRACT(tags, '$') LIKE '%"AI"%';
```

---

**카테고리:** 개발/참고자료  
**태그:** #코드 #스니펫 #참고