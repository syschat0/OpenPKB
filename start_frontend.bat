@echo off
chcp 65001 > nul
echo ========================================
echo OpenPKB 프론트엔드 개발 서버 시작
echo ========================================

echo.
echo 1. 프론트엔드 디렉토리로 이동...
cd /d "%~dp0frontend"

echo.
echo 2. 패키지 설치 및 보안 업데이트...
if not exist "node_modules" (
    echo 패키지를 설치합니다...
    npm install
) else (
    echo 패키지가 이미 설치되어 있습니다.
    echo 보안 취약점 확인 및 수정...
    npm audit fix
)

echo.
echo 3. SvelteKit 개발 서버 시작...
echo 서버 주소: http://localhost:5173
echo API 프록시: http://localhost:8000
echo.
echo 중요: 백엔드 서버(start_backend.bat)가 먼저 실행되어야 합니다!
echo.
npm run dev

echo.
echo 개발 서버가 종료되었습니다.
pause