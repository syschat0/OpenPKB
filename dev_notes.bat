@echo off
chcp 65001 > nul
echo ========================================
echo OpenPKB 개발 환경 보안 안내
echo ========================================
echo.
echo 📋 현재 상태:
echo ✅ 개발 환경 구축 완료
echo ⚠️  일부 개발용 보안 취약점 존재 (정상)
echo.
echo 🔍 보고된 취약점들:
echo • SvelteKit dev 404 XSS (개발 환경만)
echo • cookie 패키지 (개발 도구)
echo • esbuild CSRF (개발 서버만)
echo • vite 의존성 (빌드 도구)
echo.
echo 💡 중요:
echo 이 취약점들은 모두 개발 환경에서만 발생하며,
echo 프로덕션 빌드에는 포함되지 않습니다.
echo.
echo 🚀 다음 단계:
echo 1. start_backend.bat 실행
echo 2. start_frontend.bat 실행  
echo 3. http://localhost:5173 접속
echo 4. 기능 개발 시작!
echo.
echo 📚 자세한 보안 정보는 SECURITY.md 참조
echo.
pause