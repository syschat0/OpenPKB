"""
OpenPKB FastAPI 백엔드 애플리케이션
AI 기반 개인 지식 베이스 API 서버
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

from database import db

# 환경 변수 로드
load_dotenv()

# FastAPI 앱 생성
app = FastAPI(
    title="OpenPKB API",
    description="AI-enhanced Personal Knowledge Base",
    version="1.0.0"
)

# CORS 설정
frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_url, "http://localhost:3000"],  # 개발용 추가 포트
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic 모델 정의
class DocumentCreate(BaseModel):
    title: str
    content: str = ""
    folder_path: str = ""
    tags: List[str] = []

class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    folder_path: Optional[str] = None
    tags: Optional[List[str]] = None

class DocumentResponse(BaseModel):
    id: int
    title: str
    content: str
    folder_path: str
    tags: List[str]
    created_at: str
    updated_at: str

# API 엔드포인트

@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "message": "OpenPKB API Server",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }

@app.get("/api/health")
async def health_check():
    """헬스 체크"""
    try:
        # 데이터베이스 연결 테스트
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM documents")
        doc_count = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        
        return {
            "status": "healthy",
            "database": "connected",
            "document_count": doc_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")

# 문서 관리 API

@app.get("/api/documents", response_model=List[DocumentResponse])
async def get_documents(folder: Optional[str] = Query(None, description="특정 폴더의 문서만 조회")):
    """모든 문서 조회 (폴더 필터링 가능)"""
    try:
        documents = db.get_all_documents(folder_path=folder)
        return documents
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/documents", response_model=DocumentResponse)
async def create_document(document: DocumentCreate):
    """새 문서 생성"""
    try:
        document_id = db.create_document(
            title=document.title,
            content=document.content,
            folder_path=document.folder_path,
            tags=document.tags
        )
        
        # 생성된 문서 반환
        created_doc = db.get_document(document_id)
        if created_doc:
            return created_doc
        else:
            raise HTTPException(status_code=500, detail="Failed to retrieve created document")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: int):
    """ID로 문서 조회"""
    try:
        document = db.get_document(document_id)
        if document:
            return document
        else:
            raise HTTPException(status_code=404, detail="Document not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/documents/{document_id}", response_model=DocumentResponse)
async def update_document(document_id: int, document: DocumentUpdate):
    """문서 업데이트"""
    try:
        success = db.update_document(
            document_id=document_id,
            title=document.title,
            content=document.content,
            folder_path=document.folder_path,
            tags=document.tags
        )
        
        if success:
            updated_doc = db.get_document(document_id)
            return updated_doc
        else:
            raise HTTPException(status_code=404, detail="Document not found")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/documents/{document_id}")
async def delete_document(document_id: int):
    """문서 삭제"""
    try:
        success = db.delete_document(document_id)
        if success:
            return {"message": "Document deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Document not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 폴더 구조 API

@app.get("/api/folders")
async def get_folders():
    """폴더 구조 조회"""
    try:
        folders = db.get_folder_tree()
        return {
            "folders": folders,
            "total_folders": len(folders)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 검색 API

@app.get("/api/search")
async def search_documents(
    q: str = Query(..., description="검색 쿼리"),
    folder: Optional[str] = Query(None, description="특정 폴더 내에서만 검색")
):
    """전문 검색"""
    try:
        if not q.strip():
            raise HTTPException(status_code=400, detail="Search query cannot be empty")
        
        results = db.search_documents(query=q, folder_path=folder)
        return {
            "query": q,
            "folder": folder,
            "results": results,
            "count": len(results)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# AI 기능 API (Phase 3에서 구현 예정)

@app.post("/api/llm/chat")
async def chat_with_ai():
    """AI 채팅 (미구현)"""
    return {
        "message": "AI chat feature will be implemented in Phase 3",
        "status": "coming_soon"
    }

@app.post("/api/llm/categorize")
async def auto_categorize():
    """자동 분류 (미구현)"""
    return {
        "message": "Auto-categorization feature will be implemented in Phase 3",
        "status": "coming_soon"
    }

@app.post("/api/llm/tag")
async def generate_tags():
    """태그 생성 (미구현)"""
    return {
        "message": "Tag generation feature will be implemented in Phase 3",
        "status": "coming_soon"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)