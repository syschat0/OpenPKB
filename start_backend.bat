@echo off
chcp 65001 > nul
set CONDA_PATH=C:\Users\johnn\anaconda3
echo ========================================
echo OpenPKB 백엔드 서버 시작
echo ========================================

echo.
echo 1. Conda 환경 활성화 중...
call "%CONDA_PATH%\Scripts\activate.bat" openpkb

echo.
echo 2. 백엔드 디렉토리로 이동...
cd /d "%~dp0backend"

echo.
echo 3. 환경 변수 확인...
if not exist ".env" (
    echo 경고: .env 파일이 없습니다.
    echo .env.example을 복사하여 .env 파일을 만들고 API 키를 설정하세요.
    echo.
) else (
    echo .env 파일이 발견되었습니다.
)

echo.
echo 4. 데이터베이스 초기화 확인...
if not exist "openpkb.db" (
    echo 데이터베이스를 초기화합니다...
    if exist "init_db.py" (
        python init_db.py
    ) else (
        echo 경고: init_db.py 파일이 없습니다.
    )
)

echo.
echo 5. FastAPI 서버 시작...
echo 서버 주소: http://localhost:8000
echo API 문서: http://localhost:8000/docs
echo 환경: openpkb conda 환경
echo.
uvicorn main:app --reload --host 127.0.0.1 --port 8000

echo.
echo 서버가 종료되었습니다.
pause