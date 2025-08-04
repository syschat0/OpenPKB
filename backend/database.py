"""
데이터베이스 연결 및 설정
SQLite + FTS5를 사용한 전문 검색 지원
"""

import sqlite3
import json
import os
from typing import List, Dict, Optional
from datetime import datetime


class Database:
    def __init__(self, db_path: str = "./openpkb.db"):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        """데이터베이스 연결 반환"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # 딕셔너리 형태로 결과 반환
        return conn
    
    def init_db(self):
        """데이터베이스 및 테이블 초기화"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 문서 테이블 생성
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT,
                    folder_path TEXT,
                    tags TEXT, -- JSON array
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # FTS5 가상 테이블 생성 (전문 검색용)
            cursor.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(
                    title, content, tags,
                    content='documents',
                    content_rowid='id'
                )
            """)
            
            # FTS5 트리거 설정 (문서 변경 시 자동 인덱싱)
            cursor.execute("""
                CREATE TRIGGER IF NOT EXISTS documents_fts_insert AFTER INSERT ON documents
                BEGIN
                    INSERT INTO documents_fts(rowid, title, content, tags)
                    VALUES (new.id, new.title, new.content, new.tags);
                END
            """)
            
            cursor.execute("""
                CREATE TRIGGER IF NOT EXISTS documents_fts_update AFTER UPDATE ON documents
                BEGIN
                    UPDATE documents_fts SET 
                        title = new.title,
                        content = new.content,
                        tags = new.tags
                    WHERE rowid = new.id;
                END
            """)
            
            cursor.execute("""
                CREATE TRIGGER IF NOT EXISTS documents_fts_delete AFTER DELETE ON documents
                BEGIN
                    DELETE FROM documents_fts WHERE rowid = old.id;
                END
            """)
            
            conn.commit()
            print("✅ 데이터베이스 초기화 완료")
            
        except Exception as e:
            print(f"❌ 데이터베이스 초기화 오류: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()
    
    def create_document(self, title: str, content: str = "", folder_path: str = "", tags: List[str] = None) -> int:
        """새 문서 생성"""
        if tags is None:
            tags = []
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            now = datetime.now().isoformat()
            cursor.execute("""
                INSERT INTO documents (title, content, folder_path, tags, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (title, content, folder_path, json.dumps(tags, ensure_ascii=False), now, now))
            
            document_id = cursor.lastrowid
            conn.commit()
            
            return document_id
        finally:
            cursor.close()
            conn.close()
    
    def get_document(self, document_id: int) -> Optional[Dict]:
        """ID로 문서 조회"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM documents WHERE id = ?", (document_id,))
            row = cursor.fetchone()
            
            if row:
                doc = dict(row)
                doc['tags'] = json.loads(doc['tags']) if doc['tags'] else []
                return doc
            return None
        finally:
            cursor.close()
            conn.close()
    
    def get_all_documents(self, folder_path: Optional[str] = None) -> List[Dict]:
        """모든 문서 조회 (폴더 필터링 가능)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if folder_path:
                cursor.execute("SELECT * FROM documents WHERE folder_path = ? ORDER BY updated_at DESC", (folder_path,))
            else:
                cursor.execute("SELECT * FROM documents ORDER BY updated_at DESC")
            
            documents = []
            for row in cursor.fetchall():
                doc = dict(row)
                doc['tags'] = json.loads(doc['tags']) if doc['tags'] else []
                documents.append(doc)
            
            return documents
        finally:
            cursor.close()
            conn.close()
    
    def update_document(self, document_id: int, title: str = None, content: str = None, 
                       folder_path: str = None, tags: List[str] = None) -> bool:
        """문서 업데이트"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 기존 문서 조회
            existing = self.get_document(document_id)
            if not existing:
                return False
            
            # 업데이트할 필드만 변경
            new_title = title if title is not None else existing['title']
            new_content = content if content is not None else existing['content']
            new_folder_path = folder_path if folder_path is not None else existing['folder_path']
            new_tags = tags if tags is not None else existing['tags']
            
            cursor.execute("""
                UPDATE documents 
                SET title = ?, content = ?, folder_path = ?, tags = ?, updated_at = ?
                WHERE id = ?
            """, (new_title, new_content, new_folder_path, 
                  json.dumps(new_tags, ensure_ascii=False), datetime.now().isoformat(), document_id))
            
            conn.commit()
            return cursor.rowcount > 0
        finally:
            cursor.close()
            conn.close()
    
    def delete_document(self, document_id: int) -> bool:
        """문서 삭제"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM documents WHERE id = ?", (document_id,))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            cursor.close()
            conn.close()
    
    def search_documents(self, query: str, folder_path: Optional[str] = None) -> List[Dict]:
        """전문 검색"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if folder_path:
                cursor.execute("""
                    SELECT d.*, 
                           snippet(documents_fts, 1, '<mark>', '</mark>', '...', 32) as snippet,
                           rank
                    FROM documents d
                    JOIN documents_fts ON documents_fts.rowid = d.id
                    WHERE documents_fts MATCH ? AND d.folder_path = ?
                    ORDER BY rank
                """, (query, folder_path))
            else:
                cursor.execute("""
                    SELECT d.*, 
                           snippet(documents_fts, 1, '<mark>', '</mark>', '...', 32) as snippet,
                           rank
                    FROM documents d
                    JOIN documents_fts ON documents_fts.rowid = d.id
                    WHERE documents_fts MATCH ?
                    ORDER BY rank
                """, (query,))
            
            results = []
            for row in cursor.fetchall():
                doc = dict(row)
                doc['tags'] = json.loads(doc['tags']) if doc['tags'] else []
                results.append(doc)
            
            return results
        finally:
            cursor.close()
            conn.close()
    
    def get_folder_tree(self) -> Dict[str, int]:
        """폴더 구조와 문서 수 반환"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT folder_path, COUNT(*) as count
                FROM documents
                WHERE folder_path IS NOT NULL AND folder_path != ''
                GROUP BY folder_path
                ORDER BY folder_path
            """)
            
            folders = {}
            for row in cursor.fetchall():
                folders[row['folder_path']] = row['count']
            
            return folders
        finally:
            cursor.close()
            conn.close()


# 전역 데이터베이스 인스턴스
db = Database()