#!/usr/bin/env python3
"""
데이터베이스 초기화 스크립트
OpenPKB 백엔드 시작 전에 실행하여 데이터베이스를 설정합니다.
"""

import os
import sys
from database import db

def main():
    """데이터베이스 초기화 메인 함수"""
    print("🚀 OpenPKB 데이터베이스 초기화를 시작합니다...")
    
    try:
        # 데이터베이스 초기화 (database.py에서 자동 실행됨)
        print("📁 데이터베이스 파일 경로:", os.path.abspath(db.db_path))
        
        # 테스트용 간단한 쿼리 실행
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # 테이블 존재 확인
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        print("📋 생성된 테이블:", tables)
        
        # 문서 수 확인
        cursor.execute("SELECT COUNT(*) FROM documents")
        doc_count = cursor.fetchone()[0]
        print(f"📄 현재 문서 수: {doc_count}")
        
        cursor.close()
        conn.close()
        
        print("✅ 데이터베이스 초기화가 완료되었습니다!")
        print()
        print("다음 단계:")
        print("1. .env 파일에서 API 키 설정")
        print("2. start_backend.bat 실행하여 서버 시작")
        print("3. 브라우저에서 http://localhost:8000/docs 접속하여 API 문서 확인")
        
    except Exception as e:
        print(f"❌ 데이터베이스 초기화 중 오류 발생: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()