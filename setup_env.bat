@echo off
chcp 65001 > nul
set CONDA_PATH=C:\Users\johnn\anaconda3
echo ========================================
echo OpenPKB 개발 환경 설정
echo ========================================

echo.
echo Conda 경로: %CONDA_PATH%
echo.

echo.
echo 1. Conda 환경 생성 중...
call "%CONDA_PATH%\Scripts\conda.exe" create -n openpkb python=3.11 -y

echo.
echo 2. 환경 활성화 중...
call "%CONDA_PATH%\Scripts\activate.bat" openpkb

echo.
echo 3. 필요한 패키지 설치 중...
pip install fastapi uvicorn python-multipart aiofiles openai anthropic python-dotenv

echo.
echo 4. 백엔드 디렉토리 생성 중...
if not exist "backend" mkdir backend

echo.
echo 5. 프론트엔드 디렉토리 생성 중...
if not exist "frontend" mkdir frontend

echo.
echo ========================================
echo 환경 설정 완료!
echo ========================================
echo.
echo 다음 단계:
echo 1. backend\.env.example을 backend\.env로 복사하고 API 키 설정
echo 2. start_backend.bat 실행하여 백엔드 시작
echo 3. 다른 터미널에서 start_frontend.bat 실행
echo.
pause