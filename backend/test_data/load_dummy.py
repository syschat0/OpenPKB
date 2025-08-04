#!/usr/bin/env python3
"""
더미 데이터 로드 스크립트
API 테스트를 위한 샘플 문서들을 데이터베이스에 삽입합니다.
"""

import json
import sys
import os

# 부모 디렉토리를 Python path에 추가 (database.py import를 위해)
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from database import db

def load_dummy_data():
    """더미 데이터를 데이터베이스에 로드"""
    
    # JSON 파일에서 더미 데이터 읽기
    try:
        with open('documents.json', 'r', encoding='utf-8') as f:
            documents = json.load(f)
    except FileNotFoundError:
        print("❌ documents.json 파일을 찾을 수 없습니다.")
        return
    
    try:
        # 기존 데이터 삭제 (테스트용)
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM documents")
        conn.commit()
        cursor.close()
        conn.close()
        
        print("🗑️  기존 데이터를 삭제했습니다.")
        
        # 더미 문서 삽입 (database.py의 메서드 사용)
        for doc in documents:
            document_id = db.create_document(
                title=doc['title'],
                content=doc['content'],
                folder_path=doc['folder_path'],
                tags=doc['tags']
            )
            print(f"📄 문서 생성됨: ID={document_id}, 제목='{doc['title']}'")
        
        print(f"\n✅ {len(documents)}개의 더미 문서가 성공적으로 로드되었습니다!")
        
        # 로드된 데이터 확인
        all_docs = db.get_all_documents()
        print(f"📊 총 문서 수: {len(all_docs)}")
        
        # 폴더별 문서 수 확인
        folders = db.get_folder_tree()
        print("\n📁 폴더별 문서 수:")
        for folder, count in folders.items():
            print(f"  {folder}: {count}개")
        
        print("\n🎉 더미 데이터 로드 완료!")
        print("다음 단계: start_backend.bat를 실행하여 API 서버를 시작하세요.")
            
    except Exception as e:
        print(f"❌ 에러 발생: {e}")
        return

if __name__ == "__main__":
    # 현재 디렉토리가 test_data인지 확인
    if not os.path.basename(os.getcwd()) == 'test_data':
        print("❌ test_data 디렉토리에서 실행해주세요.")
        print("실행 방법:")
        print("  cd backend/test_data")  
        print("  python load_dummy.py")
        exit(1)
    
    print("🚀 더미 데이터 로드를 시작합니다...")
    load_dummy_data()